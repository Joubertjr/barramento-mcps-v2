"""
Workflow Orchestrator v2.0
Orquestra workflows entre múltiplos MCPs com arquitetura completa
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import aiohttp
import logging
import json
from datetime import datetime
from enum import Enum

# Importar configurações da arquitetura
from config.settings import WorkflowConfig
from config.observability import observability, trace_operation
from config.governance import governance

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enums
class WorkflowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class MCPType(str, Enum):
    OCEAN_PDF_SCRAPER = "ocean_pdf_scraper"
    PDF_PROCESSOR = "pdf_processor"
    WEB_SCRAPER = "web_scraper"
    MARKDOWN_PROCESSOR = "markdown_processor"
    DATA_VALIDATOR = "data_validator"

# Modelos Pydantic
class WorkflowStep(BaseModel):
    """Modelo para um passo do workflow"""
    step_id: str
    mcp_type: MCPType
    operation: str
    input_data: Dict[str, Any]
    depends_on: Optional[List[str]] = []
    timeout: Optional[int] = 300
    retry_count: Optional[int] = 3

class WorkflowRequest(BaseModel):
    """Request model para workflow completo"""
    workflow_name: str
    description: Optional[str] = None
    steps: List[WorkflowStep]
    parallel_execution: bool = True
    max_concurrent: int = 5

class WorkflowResponse(BaseModel):
    """Response model para workflow"""
    workflow_id: str
    status: WorkflowStatus
    steps_results: List[Dict[str, Any]]
    total_execution_time: float
    success_count: int
    failed_count: int
    error: Optional[str] = None

class DataScienceWorkflowRequest(BaseModel):
    """Request específico para workflow de Data Science"""
    keyword: str
    max_downloads: int = 10
    max_pages: int = 3
    extraction_fields: Optional[List[str]] = None
    include_analysis: bool = True

class DataScienceWorkflowResponse(BaseModel):
    """Response específico para workflow de Data Science"""
    workflow_id: str
    status: WorkflowStatus
    download_results: Dict[str, Any]
    processing_results: Dict[str, Any]
    analysis_results: Optional[Dict[str, Any]] = None
    total_execution_time: float
    error: Optional[str] = None

# Inicializar FastAPI
app = FastAPI(
    title="Workflow Orchestrator v2.0",
    description="Orquestrador de workflows entre MCPs com arquitetura completa",
    version="2.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WorkflowOrchestrator:
    """Orquestrador principal de workflows"""
    
    def __init__(self):
        self.config = WorkflowConfig()
        self.observability = observability
        self.governance = governance
        self.active_workflows = {}
        
        # URLs dos MCPs
        self.mcp_urls = {
            MCPType.OCEAN_PDF_SCRAPER: "http://localhost:8094",
            MCPType.PDF_PROCESSOR: "http://localhost:8000",
            MCPType.WEB_SCRAPER: "http://localhost:8001",
            MCPType.MARKDOWN_PROCESSOR: "http://localhost:8002",
            MCPType.DATA_VALIDATOR: "http://localhost:8003"
        }
    
    @trace_operation("execute_workflow", observability)
    async def execute_workflow(self, request: WorkflowRequest) -> WorkflowResponse:
        """Executa workflow completo"""
        
        workflow_id = f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Log do workflow
            self.observability.log_structured("info", "workflow_started",
                                             workflow_id=workflow_id,
                                             workflow_name=request.workflow_name,
                                             steps_count=len(request.steps))
            
            # Registrar workflow ativo
            self.active_workflows[workflow_id] = {
                "status": WorkflowStatus.RUNNING,
                "start_time": start_time,
                "request": request
            }
            
            # Executar steps
            if request.parallel_execution:
                steps_results = await self._execute_steps_parallel(request.steps, request.max_concurrent)
            else:
                steps_results = await self._execute_steps_sequential(request.steps)
            
            # Calcular resultados
            execution_time = (datetime.now() - start_time).total_seconds()
            success_count = sum(1 for result in steps_results if result.get("success", False))
            failed_count = len(steps_results) - success_count
            
            # Atualizar status
            final_status = WorkflowStatus.COMPLETED if failed_count == 0 else WorkflowStatus.FAILED
            
            self.active_workflows[workflow_id]["status"] = final_status
            self.active_workflows[workflow_id]["execution_time"] = execution_time
            
            # Métricas
            self.observability.track_workflow_execution(
                workflow_id, request.workflow_name, execution_time,
                len(request.steps), success_count, failed_count
            )
            
            return WorkflowResponse(
                workflow_id=workflow_id,
                status=final_status,
                steps_results=steps_results,
                total_execution_time=execution_time,
                success_count=success_count,
                failed_count=failed_count
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.active_workflows[workflow_id]["status"] = WorkflowStatus.FAILED
            self.observability.track_error("workflow_error", "execute_workflow", str(e))
            
            return WorkflowResponse(
                workflow_id=workflow_id,
                status=WorkflowStatus.FAILED,
                steps_results=[],
                total_execution_time=execution_time,
                success_count=0,
                failed_count=len(request.steps),
                error=str(e)
            )
    
    async def _execute_steps_parallel(self, steps: List[WorkflowStep], max_concurrent: int) -> List[Dict[str, Any]]:
        """Executa steps em paralelo com limite de concorrência"""
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def execute_step_with_semaphore(step: WorkflowStep):
            async with semaphore:
                return await self._execute_single_step(step)
        
        tasks = [execute_step_with_semaphore(step) for step in steps]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Processar resultados
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "step_id": steps[i].step_id,
                    "success": False,
                    "error": str(result),
                    "execution_time": 0
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    async def _execute_steps_sequential(self, steps: List[WorkflowStep]) -> List[Dict[str, Any]]:
        """Executa steps sequencialmente"""
        
        results = []
        for step in steps:
            result = await self._execute_single_step(step)
            results.append(result)
            
            # Se step falhou e não tem retry, parar execução
            if not result.get("success", False) and step.retry_count == 0:
                break
        
        return results
    
    async def _execute_single_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Executa um único step"""
        
        start_time = datetime.now()
        
        try:
            # Log do step
            self.observability.log_structured("info", "workflow_step_started",
                                             step_id=step.step_id,
                                             mcp_type=step.mcp_type,
                                             operation=step.operation)
            
            # Obter URL do MCP
            mcp_url = self.mcp_urls.get(step.mcp_type)
            if not mcp_url:
                raise ValueError(f"MCP não configurado: {step.mcp_type}")
            
            # Executar operação no MCP
            result = await self._call_mcp_operation(mcp_url, step.operation, step.input_data)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "step_id": step.step_id,
                "mcp_type": step.mcp_type,
                "operation": step.operation,
                "success": True,
                "result": result,
                "execution_time": execution_time
            }
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.observability.track_error("step_error", step.step_id, str(e))
            
            return {
                "step_id": step.step_id,
                "mcp_type": step.mcp_type,
                "operation": step.operation,
                "success": False,
                "error": str(e),
                "execution_time": execution_time
            }
    
    async def _call_mcp_operation(self, mcp_url: str, operation: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Chama operação em um MCP"""
        
        async with aiohttp.ClientSession() as session:
            # Construir URL baseada na operação
            if operation == "workflow/ocean_pdf":
                url = f"{mcp_url}/{operation}"
            elif operation == "process":
                url = f"{mcp_url}/{operation}"
            else:
                url = f"{mcp_url}/{operation}"
            
            # Fazer requisição
            async with session.post(url, json=input_data, timeout=300) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise HTTPException(status_code=response.status, detail=error_text)
    
    @trace_operation("execute_data_science_workflow", observability)
    async def execute_data_science_workflow(self, request: DataScienceWorkflowRequest) -> DataScienceWorkflowResponse:
        """Executa workflow específico para Data Science"""
        
        workflow_id = f"datascience_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Log do workflow
            self.observability.log_structured("info", "datascience_workflow_started",
                                             workflow_id=workflow_id,
                                             keyword=request.keyword,
                                             max_downloads=request.max_downloads)
            
            # Step 1: Download de PDFs (Ocean PDF Scraper)
            download_step = WorkflowStep(
                step_id="download_pdfs",
                mcp_type=MCPType.OCEAN_PDF_SCRAPER,
                operation="workflow/ocean_pdf",
                input_data={
                    "keyword": request.keyword,
                    "max_downloads": request.max_downloads,
                    "max_pages": request.max_pages
                }
            )
            
            download_result = await self._execute_single_step(download_step)
            
            if not download_result["success"]:
                raise Exception(f"Falha no download: {download_result['error']}")
            
            # Step 2: Processar PDFs (PDF Processor)
            processing_step = WorkflowStep(
                step_id="process_pdfs",
                mcp_type=MCPType.PDF_PROCESSOR,
                operation="process/verified",
                input_data={
                    "pdf_directory": "_download/verificados",
                    "extraction_fields": request.extraction_fields or [
                        "title", "author", "summary", "data_science_topics",
                        "programming_languages", "tools_frameworks"
                    ],
                    "output_format": "json",
                    "max_concurrent": 3
                }
            )
            
            processing_result = await self._execute_single_step(processing_step)
            
            if not processing_result["success"]:
                raise Exception(f"Falha no processamento: {processing_result['error']}")
            
            # Step 3: Análise (opcional)
            analysis_result = None
            if request.include_analysis:
                analysis_result = await self._perform_data_science_analysis(
                    processing_result["result"]
                )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Métricas
            self.observability.track_data_science_workflow(
                workflow_id, request.keyword, execution_time,
                download_result["result"].get("successful_downloads", 0),
                processing_result["result"].get("successful_files", 0)
            )
            
            return DataScienceWorkflowResponse(
                workflow_id=workflow_id,
                status=WorkflowStatus.COMPLETED,
                download_results=download_result["result"],
                processing_results=processing_result["result"],
                analysis_results=analysis_result,
                total_execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.observability.track_error("datascience_workflow_error", "execute_data_science_workflow", str(e))
            
            return DataScienceWorkflowResponse(
                workflow_id=workflow_id,
                status=WorkflowStatus.FAILED,
                download_results={},
                processing_results={},
                total_execution_time=execution_time,
                error=str(e)
            )
    
    async def _perform_data_science_analysis(self, processing_results: Dict[str, Any]) -> Dict[str, Any]:
        """Realiza análise dos resultados de processamento"""
        
        processed_files = processing_results.get("processed_files", [])
        
        # Análise agregada
        all_topics = []
        all_languages = []
        all_tools = []
        
        for file_result in processed_files:
            if file_result.get("success", False):
                extracted_data = file_result.get("result", {}).get("extracted_data", {})
                
                # Coletar tópicos
                topics = extracted_data.get("data_science_topics", [])
                all_topics.extend(topics)
                
                # Coletar linguagens
                languages = extracted_data.get("programming_languages", [])
                all_languages.extend(languages)
                
                # Coletar ferramentas
                tools = extracted_data.get("tools_frameworks", [])
                all_tools.extend(tools)
        
        # Análise estatística
        from collections import Counter
        
        topic_counts = Counter(all_topics)
        language_counts = Counter(all_languages)
        tool_counts = Counter(all_tools)
        
        return {
            "total_files_analyzed": len([f for f in processed_files if f.get("success", False)]),
            "top_topics": topic_counts.most_common(10),
            "top_languages": language_counts.most_common(10),
            "top_tools": tool_counts.most_common(10),
            "analysis_summary": {
                "unique_topics": len(topic_counts),
                "unique_languages": len(language_counts),
                "unique_tools": len(tool_counts)
            }
        }

# Instância global do orquestrador
orchestrator = WorkflowOrchestrator()

# Endpoints
@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "Workflow Orchestrator v2.0",
        "version": "2.0.0",
        "status": "running",
        "architecture": "v2.0_complete",
        "capabilities": [
            "Orquestração de workflows entre MCPs",
            "Execução paralela e sequencial",
            "Workflows específicos para Data Science",
            "Observabilidade nativa",
            "Governança GitOps",
            "Análise agregada de resultados"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "workflow_orchestrator",
        "version": "2.0.0",
        "active_workflows": len(orchestrator.active_workflows)
    }

@app.post("/workflow/execute", response_model=WorkflowResponse)
async def execute_workflow_endpoint(request: WorkflowRequest):
    """Endpoint para executar workflow genérico"""
    return await orchestrator.execute_workflow(request)

@app.post("/workflow/datascience", response_model=DataScienceWorkflowResponse)
async def execute_data_science_workflow_endpoint(request: DataScienceWorkflowRequest):
    """Endpoint para workflow específico de Data Science"""
    return await orchestrator.execute_data_science_workflow(request)

@app.get("/workflows/active")
async def get_active_workflows():
    """Retorna workflows ativos"""
    return {
        "active_workflows": orchestrator.active_workflows,
        "count": len(orchestrator.active_workflows)
    }

@app.get("/mcp/status")
async def get_mcp_status():
    """Verifica status de todos os MCPs"""
    
    mcp_status = {}
    
    for mcp_type, url in orchestrator.mcp_urls.items():
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{url}/health", timeout=10) as response:
                    mcp_status[mcp_type] = {
                        "url": url,
                        "status": "healthy" if response.status == 200 else "unhealthy",
                        "response_code": response.status
                    }
        except Exception as e:
            mcp_status[mcp_type] = {
                "url": url,
                "status": "unreachable",
                "error": str(e)
            }
    
    return {
        "mcp_status": mcp_status,
        "healthy_count": sum(1 for status in mcp_status.values() if status["status"] == "healthy"),
        "total_count": len(mcp_status)
    }

@app.get("/metrics")
async def get_metrics():
    """Endpoint de métricas Prometheus"""
    return {
        "service": "workflow_orchestrator",
        "version": "2.0.0",
        "uptime": "running",
        "active_workflows": len(orchestrator.active_workflows),
        "metrics_available": True
    }

# Middleware para métricas
@app.middleware("http")
async def metrics_middleware(request, call_next):
    """Middleware para coleta de métricas"""
    start_time = datetime.now()
    
    response = await call_next(request)
    
    processing_time = (datetime.now() - start_time).total_seconds()
    
    # Coletar métricas
    observability.log_structured("info", "request_completed",
                               method=request.method,
                               endpoint=request.url.path,
                               status_code=response.status_code,
                               duration=processing_time)
    
    return response

if __name__ == "__main__":
    import uvicorn
    
    # Criar snapshot inicial
    initial_config = {
        "version": "2.0.0",
        "max_concurrent_workflows": orchestrator.config.MAX_CONCURRENT_WORKFLOWS,
        "mcp_urls": orchestrator.mcp_urls
    }
    
    try:
        snapshot_id = governance.create_mcp_snapshot(initial_config)
        logger.info(f"Initial snapshot created: {snapshot_id}")
    except Exception as e:
        logger.warning(f"Could not create initial snapshot: {e}")
    
    # Iniciar servidor
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=orchestrator.config.SERVICE_PORT,
        log_level="info"
    )
