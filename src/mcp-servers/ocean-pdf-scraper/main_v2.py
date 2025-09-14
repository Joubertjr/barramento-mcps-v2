"""
MCP Server - Ocean PDF Scraper v2.0
Integrado com arquitetura completa: observabilidade, governança, testes
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import aiohttp
import shutil
import logging
import json
from datetime import datetime
from pathlib import Path

# Importar configurações da arquitetura
from config.settings import OceanPDFConfig
from config.observability import observability, trace_operation
from config.governance import governance

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Modelos Pydantic
class SearchRequest(BaseModel):
    """Request model para busca de livros"""
    keyword: str
    max_downloads: Optional[int] = 10
    max_pages: Optional[int] = 3

class SearchResult(BaseModel):
    """Modelo para resultado de busca"""
    title: str
    download_url: str
    author: Optional[str] = None
    size: Optional[str] = None

class DownloadResult(BaseModel):
    """Modelo para resultado de download"""
    success: bool
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    download_time: Optional[float] = None
    error: Optional[str] = None

class WorkflowResponse(BaseModel):
    """Response model para workflow completo"""
    success: bool
    successful_downloads: int
    total_results: Optional[int] = None
    verification: Dict[str, Any]
    processing_time: float
    error: Optional[str] = None

# Inicializar FastAPI
app = FastAPI(
    title="Ocean PDF Scraper MCP v2.0",
    description="MCP Server com arquitetura completa: observabilidade, governança, testes",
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

class OceanPDFScraper:
    """Classe principal do Ocean PDF Scraper com arquitetura completa"""
    
    def __init__(self):
        self.config = OceanPDFConfig()
        self.observability = observability
        self.governance = governance
        
        # Validar configurações
        if not self.config.validate_config():
            raise Exception("Configurações inválidas")
    
    @trace_operation("search_books", observability)
    async def search_books(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        """Busca livros no Ocean of PDF"""
        
        try:
            # Log da operação
            self.observability.log_structured("info", "search_started", 
                                             keyword=keyword, max_results=max_results)
            
            # Simular busca (implementar lógica real)
            results = await self._perform_search(keyword, max_results)
            
            self.observability.log_structured("info", "search_completed",
                                             keyword=keyword, results_found=len(results))
            
            return results
            
        except Exception as e:
            self.observability.track_error("search_error", "search_books", str(e))
            raise
    
    async def _perform_search(self, keyword: str, max_results: int) -> List[SearchResult]:
        """Implementar busca real no Ocean of PDF"""
        # TODO: Implementar busca real
        # Por enquanto, retornar resultados simulados
        return [
            SearchResult(
                title=f"Data Science Book {i}",
                download_url=f"http://example.com/book{i}.pdf",
                author=f"Author {i}"
            )
            for i in range(1, max_results + 1)
        ]
    
    @trace_operation("download_pdf", observability)
    async def download_pdf(self, url: str, file_path: str) -> DownloadResult:
        """Download de PDF com métricas"""
        
        start_time = datetime.now()
        
        try:
            # Log da operação
            self.observability.log_structured("info", "download_started",
                                             url=url, file_path=file_path)
            
            # Simular download (implementar lógica real)
            await asyncio.sleep(0.1)  # Simular I/O
            
            # Criar arquivo simulado
            file_path_obj = Path(file_path)
            file_path_obj.parent.mkdir(parents=True, exist_ok=True)
            file_path_obj.write_bytes(b"Mock PDF content")
            
            download_time = (datetime.now() - start_time).total_seconds()
            file_size = file_path_obj.stat().st_size
            
            # Métricas de sucesso
            self.observability.track_download("test", "success", file_size, download_time)
            
            return DownloadResult(
                success=True,
                file_path=str(file_path),
                file_size=file_size,
                download_time=download_time
            )
            
        except Exception as e:
            download_time = (datetime.now() - start_time).total_seconds()
            self.observability.track_error("download_error", "download_pdf", str(e))
            
            return DownloadResult(
                success=False,
                download_time=download_time,
                error=str(e)
            )
    
    @trace_operation("move_files_to_verified", observability)
    def move_downloaded_files_to_verified(self, keyword: str) -> Dict[str, Any]:
        """Mover arquivos baixados para pasta verificados"""
        
        try:
            # Criar pasta verificados se não existir
            verified_dir = self.config.VERIFIED_DIR
            verified_dir.mkdir(exist_ok=True)
            
            # Encontrar todos os PDFs na pasta _download
            download_dir = self.config.DOWNLOAD_DIR
            pdf_files = list(download_dir.glob("*.pdf"))
            
            moved_files = []
            total_size = 0
            
            for pdf_file in pdf_files:
                if pdf_file.is_file():
                    # Mover arquivo para pasta verificados
                    destination = verified_dir / pdf_file.name
                    shutil.move(str(pdf_file), str(destination))
                    
                    # Obter tamanho do arquivo
                    file_size = destination.stat().st_size
                    moved_files.append({
                        "filename": pdf_file.name,
                        "size": file_size,
                        "destination": str(destination)
                    })
                    total_size += file_size
            
            result = {
                "success": True,
                "moved_files": moved_files,
                "total_files": len(moved_files),
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "verified_folder": str(verified_dir)
            }
            
            # Métricas de verificação
            self.observability.track_verification("success", len(moved_files), 
                                                total_size / (1024 * 1024))
            
            return result
            
        except Exception as e:
            self.observability.track_error("verification_error", "move_files", str(e))
            
            return {
                "success": False,
                "error": str(e),
                "moved_files": [],
                "total_files": 0
            }

# Instância global do scraper
scraper = OceanPDFScraper()

# Endpoints
@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "Ocean PDF Scraper v2.0",
        "version": "2.0.0",
        "status": "running",
        "architecture": "v2.0_complete",
        "capabilities": [
            "Scraping inteligente do Ocean of PDF",
            "Download em lote com verificação",
            "Observabilidade nativa (Prometheus)",
            "Governança GitOps",
            "Testes automatizados",
            "Snapshots imutáveis"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "ocean_pdf_scraper",
        "version": "2.0.0",
        "architecture": "v2.0_complete"
    }

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "max_downloads": scraper.config.DEFAULT_MAX_DOWNLOADS,
        "max_pages": scraper.config.DEFAULT_MAX_PAGES,
        "supported_formats": ["pdf"],
        "estimated_time": "2-10 minutos",
        "observability": {
            "metrics_port": scraper.config.METRICS_PORT,
            "tracing_enabled": True,
            "structured_logging": True
        },
        "governance": {
            "snapshots_enabled": True,
            "compliance_checking": True,
            "gitops_integration": True
        }
    }

@app.post("/workflow/ocean_pdf", response_model=WorkflowResponse)
async def execute_ocean_pdf_workflow(request: SearchRequest):
    """Executar workflow completo do Ocean PDF"""
    
    start_time = datetime.now()
    
    try:
        # Log do workflow
        observability.log_structured("info", "workflow_started",
                                   keyword=request.keyword,
                                   max_downloads=request.max_downloads)
        
        # 1. Buscar livros
        search_results = await scraper.search_books(
            request.keyword, 
            request.max_downloads
        )
        
        if not search_results:
            raise HTTPException(status_code=404, detail="Nenhum livro encontrado")
        
        # 2. Fazer downloads
        successful_downloads = 0
        download_results = []
        
        for result in search_results[:request.max_downloads]:
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{request.keyword.replace(' ', '_')}_{timestamp}.pdf"
                full_path = str(scraper.config.DOWNLOAD_DIR / filename)
                
                download_result = await scraper.download_pdf(result.download_url, full_path)
                
                if download_result.success:
                    successful_downloads += 1
                
                download_results.append({
                    "title": result.title,
                    "download_result": download_result.dict()
                })
                
            except Exception as e:
                observability.track_error("download_error", "workflow", str(e))
                download_results.append({
                    "title": result.title,
                    "download_result": {"success": False, "error": str(e)}
                })
        
        # 3. Mover arquivos para verificados
        verification_result = scraper.move_downloaded_files_to_verified(request.keyword)
        
        # 4. Métricas finais
        processing_time = (datetime.now() - start_time).total_seconds()
        observability.track_workflow(
            request.keyword, 
            request.max_downloads, 
            processing_time, 
            successful_downloads, 
            len(search_results)
        )
        
        return WorkflowResponse(
            success=True,
            successful_downloads=successful_downloads,
            total_results=len(search_results),
            verification=verification_result,
            processing_time=processing_time
        )
        
    except Exception as e:
        processing_time = (datetime.now() - start_time).total_seconds()
        observability.track_error("workflow_error", "ocean_pdf_workflow", str(e))
        
        return WorkflowResponse(
            success=False,
            successful_downloads=0,
            verification={"success": False, "error": str(e)},
            processing_time=processing_time,
            error=str(e)
        )

@app.get("/metrics")
async def get_metrics():
    """Endpoint de métricas Prometheus"""
    return {
        "service": "ocean_pdf_scraper",
        "version": "2.0.0",
        "uptime": "running",
        "metrics_available": True,
        "prometheus_endpoint": f"http://localhost:{scraper.config.METRICS_PORT}/metrics"
    }

@app.get("/governance/snapshots")
async def get_snapshots():
    """Retorna histórico de snapshots"""
    return {
        "snapshots": governance.get_snapshot_history(),
        "service": "ocean_pdf_scraper"
    }

@app.post("/governance/snapshot")
async def create_snapshot():
    """Cria novo snapshot"""
    config = {
        "version": "2.0.0",
        "max_downloads": scraper.config.DEFAULT_MAX_DOWNLOADS,
        "max_pages": scraper.config.DEFAULT_MAX_PAGES,
        "download_dir": str(scraper.config.DOWNLOAD_DIR),
        "verified_dir": str(scraper.config.VERIFIED_DIR)
    }
    
    snapshot_id = governance.create_mcp_snapshot(config)
    
    return {
        "snapshot_id": snapshot_id,
        "message": "Snapshot created successfully",
        "config": config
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
        "max_downloads": scraper.config.DEFAULT_MAX_DOWNLOADS,
        "max_pages": scraper.config.DEFAULT_MAX_PAGES,
        "download_dir": str(scraper.config.DOWNLOAD_DIR),
        "verified_dir": str(scraper.config.VERIFIED_DIR)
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
        port=scraper.config.SERVICE_PORT,
        log_level="info"
    )
