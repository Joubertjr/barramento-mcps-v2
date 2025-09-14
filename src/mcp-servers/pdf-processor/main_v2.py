"""
MCP Server - PDF Processor v2.0
Processa PDFs baixados pelo Ocean PDF Scraper com arquitetura completa
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import PyPDF2
import pdfplumber
import io
import asyncio
import logging
import json
from datetime import datetime
from pathlib import Path

# Importar configurações da arquitetura
from config.settings import PDFProcessorConfig
from config.observability import observability, trace_operation
from config.governance import governance

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Modelos Pydantic
class PDFProcessingRequest(BaseModel):
    """Request model para processamento de PDF"""
    pdf_path: str
    extraction_fields: Optional[List[str]] = None
    output_format: str = "json"
    max_pages: Optional[int] = None
    include_images: bool = False
    include_tables: bool = True

class PDFProcessingResponse(BaseModel):
    """Response model para processamento de PDF"""
    success: bool
    extracted_data: Dict[str, Any]
    metadata: Dict[str, Any]
    processing_time: float
    file_info: Dict[str, Any]
    error: Optional[str] = None

class BatchProcessingRequest(BaseModel):
    """Request model para processamento em lote"""
    pdf_directory: str
    extraction_fields: Optional[List[str]] = None
    output_format: str = "json"
    max_concurrent: int = 5

class BatchProcessingResponse(BaseModel):
    """Response model para processamento em lote"""
    success: bool
    processed_files: List[Dict[str, Any]]
    total_files: int
    successful_files: int
    failed_files: int
    total_processing_time: float
    error: Optional[str] = None

# Inicializar FastAPI
app = FastAPI(
    title="PDF Processor MCP v2.0",
    description="Processamento avançado de PDFs com arquitetura completa",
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

class PDFProcessor:
    """Classe principal do processador de PDF com arquitetura v2.0"""
    
    def __init__(self):
        self.config = PDFProcessorConfig()
        self.observability = observability
        self.governance = governance
        
        # Validar configurações
        if not self.config.validate_config():
            raise Exception("Configurações inválidas")
    
    @trace_operation("process_pdf", observability)
    async def process_pdf(self, request: PDFProcessingRequest) -> PDFProcessingResponse:
        """Processa um PDF individual"""
        
        start_time = datetime.now()
        
        try:
            # Log da operação
            self.observability.log_structured("info", "pdf_processing_started",
                                             pdf_path=request.pdf_path,
                                             extraction_fields=request.extraction_fields)
            
            # Verificar se arquivo existe
            pdf_path = Path(request.pdf_path)
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF não encontrado: {request.pdf_path}")
            
            # Processar PDF
            result = await self._extract_pdf_data(pdf_path, request)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Métricas de sucesso
            self.observability.track_pdf_processing(
                "success", 
                processing_time, 
                result["metadata"]["page_count"],
                result["file_info"]["file_size"]
            )
            
            return PDFProcessingResponse(
                success=True,
                extracted_data=result["extracted_data"],
                metadata=result["metadata"],
                processing_time=processing_time,
                file_info=result["file_info"]
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Log do erro
            self.observability.log_structured("error", "pdf_processing_failed",
                                             pdf_path=request.pdf_path,
                                             error=str(e),
                                             processing_time=processing_time)
            
            # Métricas de erro
            self.observability.track_error("pdf_processing_error", "process_pdf", str(e))
            
            return PDFProcessingResponse(
                success=False,
                extracted_data={},
                metadata={},
                processing_time=processing_time,
                file_info={},
                error=str(e)
            )
    
    async def _extract_pdf_data(self, pdf_path: Path, request: PDFProcessingRequest) -> Dict[str, Any]:
        """Extrai dados do PDF"""
        
        # Informações do arquivo
        file_info = {
            "filename": pdf_path.name,
            "file_path": str(pdf_path),
            "file_size": pdf_path.stat().st_size,
            "created_at": datetime.fromtimestamp(pdf_path.stat().st_ctime).isoformat()
        }
        
        # Extrair texto com pdfplumber (melhor para PDFs complexos)
        extracted_text = ""
        metadata = {}
        tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Metadados
                metadata = {
                    "title": pdf.metadata.get("Title", "") if pdf.metadata else "",
                    "author": pdf.metadata.get("Author", "") if pdf.metadata else "",
                    "subject": pdf.metadata.get("Subject", "") if pdf.metadata else "",
                    "creator": pdf.metadata.get("Creator", "") if pdf.metadata else "",
                    "producer": pdf.metadata.get("Producer", "") if pdf.metadata else "",
                    "creation_date": str(pdf.metadata.get("CreationDate", "")) if pdf.metadata else "",
                    "modification_date": str(pdf.metadata.get("ModDate", "")) if pdf.metadata else "",
                    "page_count": len(pdf.pages),
                    "file_size": file_info["file_size"]
                }
                
                # Extrair texto
                pages_to_process = pdf.pages[:request.max_pages] if request.max_pages else pdf.pages
                
                for i, page in enumerate(pages_to_process):
                    page_text = page.extract_text()
                    if page_text:
                        extracted_text += f"\\n\\n--- Página {i+1} ---\\n\\n{page_text}"
                    
                    # Extrair tabelas se solicitado
                    if request.include_tables:
                        page_tables = page.extract_tables()
                        for table in page_tables:
                            tables.append({
                                "page": i+1,
                                "table_data": table
                            })
                
                if not extracted_text.strip():
                    # Fallback para PyPDF2
                    extracted_text = await self._extract_with_pypdf2(pdf_path)
        
        except Exception as e:
            # Fallback para PyPDF2
            extracted_text = await self._extract_with_pypdf2(pdf_path)
            metadata = {"error": f"pdfplumber failed, used PyPDF2: {str(e)}"}
        
        # Processar campos específicos
        extracted_data = await self._extract_specific_fields(
            extracted_text, 
            request.extraction_fields or ["title", "author", "summary", "keywords"]
        )
        
        # Adicionar dados extraídos
        extracted_data.update({
            "full_text": extracted_text[:self.config.MAX_TEXT_LENGTH],  # Limitar tamanho
            "tables": tables if request.include_tables else [],
            "text_length": len(extracted_text),
            "pages_processed": len(pages_to_process) if request.max_pages else metadata.get("page_count", 0)
        })
        
        return {
            "extracted_data": extracted_data,
            "metadata": metadata,
            "file_info": file_info
        }
    
    async def _extract_with_pypdf2(self, pdf_path: Path) -> str:
        """Fallback para extração com PyPDF2"""
        try:
            with open(pdf_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\\n"
                return text
        except Exception as e:
            raise Exception(f"Erro na extração com PyPDF2: {str(e)}")
    
    async def _extract_specific_fields(self, text: str, fields: List[str]) -> Dict[str, Any]:
        """Extrai campos específicos do texto"""
        extracted_data = {}
        text_lower = text.lower()
        
        for field in fields:
            if field == "title":
                extracted_data[field] = self._extract_title(text)
            elif field == "author":
                extracted_data[field] = self._extract_author(text)
            elif field == "summary":
                extracted_data[field] = self._extract_summary(text)
            elif field == "keywords":
                extracted_data[field] = self._extract_keywords(text_lower)
            elif field == "data_science_topics":
                extracted_data[field] = self._extract_data_science_topics(text_lower)
            elif field == "programming_languages":
                extracted_data[field] = self._extract_programming_languages(text_lower)
            elif field == "tools_frameworks":
                extracted_data[field] = self._extract_tools_frameworks(text_lower)
            else:
                extracted_data[field] = f"Campo {field} não implementado"
        
        return extracted_data
    
    def _extract_title(self, text: str) -> str:
        """Extrai título do PDF"""
        lines = text.split('\\n')[:10]
        for line in lines:
            if len(line.strip()) > 10 and len(line.strip()) < 100:
                return line.strip()
        return "Título não identificado"
    
    def _extract_author(self, text: str) -> str:
        """Extrai autor do PDF"""
        lines = text.split('\\n')[:20]
        for line in lines:
            if any(keyword in line.lower() for keyword in ['author', 'by', 'written by']):
                return line.strip()
        return "Autor não identificado"
    
    def _extract_summary(self, text: str) -> str:
        """Extrai resumo do PDF"""
        # Buscar seção de resumo ou abstract
        lines = text.split('\\n')
        summary_start = -1
        
        for i, line in enumerate(lines):
            if any(keyword in line.lower() for keyword in ['abstract', 'resumo', 'summary']):
                summary_start = i
                break
        
        if summary_start != -1 and summary_start + 10 < len(lines):
            summary_lines = lines[summary_start:summary_start+10]
            return ' '.join(summary_lines).strip()[:500]
        
        # Fallback: primeiras linhas significativas
        meaningful_lines = [line for line in lines[:20] if len(line.strip()) > 50]
        if meaningful_lines:
            return ' '.join(meaningful_lines[:3]).strip()[:500]
        
        return "Resumo não disponível"
    
    def _extract_keywords(self, text_lower: str) -> List[str]:
        """Extrai palavras-chave relacionadas a data science"""
        data_science_keywords = [
            'machine learning', 'deep learning', 'neural networks', 'ai', 'artificial intelligence',
            'data analysis', 'statistics', 'regression', 'classification', 'clustering',
            'python', 'r', 'sql', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch',
            'big data', 'hadoop', 'spark', 'data visualization', 'matplotlib', 'seaborn',
            'data mining', 'predictive modeling', 'feature engineering', 'model evaluation'
        ]
        
        found_keywords = []
        for keyword in data_science_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords[:10]  # Limitar a 10 keywords
    
    def _extract_data_science_topics(self, text_lower: str) -> List[str]:
        """Extrai tópicos específicos de data science"""
        topics = []
        
        topic_patterns = {
            'supervised learning': ['supervised', 'classification', 'regression', 'training data'],
            'unsupervised learning': ['unsupervised', 'clustering', 'dimensionality reduction'],
            'deep learning': ['deep learning', 'neural networks', 'cnn', 'rnn', 'lstm'],
            'natural language processing': ['nlp', 'text mining', 'sentiment analysis', 'word embeddings'],
            'computer vision': ['computer vision', 'image processing', 'object detection'],
            'time series': ['time series', 'forecasting', 'temporal data'],
            'recommendation systems': ['recommendation', 'collaborative filtering', 'content-based'],
            'reinforcement learning': ['reinforcement learning', 'rl', 'q-learning']
        }
        
        for topic, patterns in topic_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                topics.append(topic)
        
        return topics
    
    def _extract_programming_languages(self, text_lower: str) -> List[str]:
        """Extrai linguagens de programação mencionadas"""
        languages = []
        
        lang_patterns = {
            'Python': ['python', 'pandas', 'numpy', 'scikit-learn', 'matplotlib'],
            'R': ['r language', 'r programming', 'ggplot2', 'dplyr'],
            'SQL': ['sql', 'database', 'mysql', 'postgresql'],
            'Java': ['java', 'scala', 'spark'],
            'JavaScript': ['javascript', 'node.js', 'd3.js'],
            'Julia': ['julia', 'julia language'],
            'MATLAB': ['matlab', 'matlab programming']
        }
        
        for lang, patterns in lang_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                languages.append(lang)
        
        return list(set(languages))  # Remover duplicatas
    
    def _extract_tools_frameworks(self, text_lower: str) -> List[str]:
        """Extrai ferramentas e frameworks mencionados"""
        tools = []
        
        tool_patterns = {
            'TensorFlow': ['tensorflow', 'tf'],
            'PyTorch': ['pytorch', 'torch'],
            'Scikit-learn': ['scikit-learn', 'sklearn'],
            'Pandas': ['pandas'],
            'NumPy': ['numpy'],
            'Matplotlib': ['matplotlib'],
            'Seaborn': ['seaborn'],
            'Jupyter': ['jupyter', 'notebook'],
            'Apache Spark': ['spark', 'apache spark'],
            'Hadoop': ['hadoop'],
            'Kubernetes': ['kubernetes', 'k8s'],
            'Docker': ['docker', 'containerization'],
            'Git': ['git', 'version control'],
            'AWS': ['aws', 'amazon web services'],
            'Google Cloud': ['google cloud', 'gcp'],
            'Azure': ['azure', 'microsoft azure']
        }
        
        for tool, patterns in tool_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                tools.append(tool)
        
        return list(set(tools))  # Remover duplicatas

# Instância global do processador
pdf_processor = PDFProcessor()

# Endpoints
@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "PDF Processor v2.0",
        "version": "2.0.0",
        "status": "running",
        "architecture": "v2.0_complete",
        "capabilities": [
            "Processamento avançado de PDFs",
            "Extração de texto e metadados",
            "Análise de conteúdo específica",
            "Processamento em lote",
            "Observabilidade nativa",
            "Governança GitOps"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "pdf_processor",
        "version": "2.0.0",
        "architecture": "v2.0_complete"
    }

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "max_file_size": pdf_processor.config.MAX_FILE_SIZE,
        "max_text_length": pdf_processor.config.MAX_TEXT_LENGTH,
        "supported_formats": ["pdf"],
        "extraction_fields": [
            "title", "author", "summary", "keywords",
            "data_science_topics", "programming_languages", "tools_frameworks"
        ],
        "estimated_time": "5-30 segundos por PDF",
        "observability": {
            "metrics_enabled": True,
            "structured_logging": True
        }
    }

@app.post("/process", response_model=PDFProcessingResponse)
async def process_pdf_endpoint(request: PDFProcessingRequest):
    """Endpoint para processar um PDF"""
    return await pdf_processor.process_pdf(request)

@app.post("/process/batch", response_model=BatchProcessingResponse)
async def process_batch_endpoint(request: BatchProcessingRequest):
    """Endpoint para processamento em lote"""
    
    start_time = datetime.now()
    
    try:
        # Log da operação
        observability.log_structured("info", "batch_processing_started",
                                   directory=request.pdf_directory,
                                   max_concurrent=request.max_concurrent)
        
        # Encontrar todos os PDFs no diretório
        pdf_dir = Path(request.pdf_directory)
        if not pdf_dir.exists():
            raise FileNotFoundError(f"Diretório não encontrado: {request.pdf_directory}")
        
        pdf_files = list(pdf_dir.glob("*.pdf"))
        
        if not pdf_files:
            raise ValueError("Nenhum arquivo PDF encontrado no diretório")
        
        # Processar em lotes
        processed_files = []
        successful_files = 0
        failed_files = 0
        
        # Processar com semáforo para limitar concorrência
        semaphore = asyncio.Semaphore(request.max_concurrent)
        
        async def process_single_pdf(pdf_file: Path):
            async with semaphore:
                try:
                    pdf_request = PDFProcessingRequest(
                        pdf_path=str(pdf_file),
                        extraction_fields=request.extraction_fields,
                        output_format=request.output_format
                    )
                    
                    result = await pdf_processor.process_pdf(pdf_request)
                    
                    return {
                        "filename": pdf_file.name,
                        "success": result.success,
                        "processing_time": result.processing_time,
                        "metadata": result.metadata,
                        "error": result.error
                    }
                    
                except Exception as e:
                    return {
                        "filename": pdf_file.name,
                        "success": False,
                        "processing_time": 0,
                        "metadata": {},
                        "error": str(e)
                    }
        
        # Executar processamento paralelo
        tasks = [process_single_pdf(pdf_file) for pdf_file in pdf_files]
        results = await asyncio.gather(*tasks)
        
        # Processar resultados
        for result in results:
            processed_files.append(result)
            if result["success"]:
                successful_files += 1
            else:
                failed_files += 1
        
        total_processing_time = (datetime.now() - start_time).total_seconds()
        
        # Métricas
        observability.track_batch_processing(
            "completed",
            total_processing_time,
            len(pdf_files),
            successful_files,
            failed_files
        )
        
        return BatchProcessingResponse(
            success=True,
            processed_files=processed_files,
            total_files=len(pdf_files),
            successful_files=successful_files,
            failed_files=failed_files,
            total_processing_time=total_processing_time
        )
        
    except Exception as e:
        total_processing_time = (datetime.now() - start_time).total_seconds()
        
        observability.track_error("batch_processing_error", "process_batch", str(e))
        
        return BatchProcessingResponse(
            success=False,
            processed_files=[],
            total_files=0,
            successful_files=0,
            failed_files=0,
            total_processing_time=total_processing_time,
            error=str(e)
        )

@app.post("/process/verified")
async def process_verified_pdfs():
    """Processa todos os PDFs na pasta verificados"""
    
    request = BatchProcessingRequest(
        pdf_directory="_download/verificados",
        extraction_fields=[
            "title", "author", "summary", "keywords",
            "data_science_topics", "programming_languages", "tools_frameworks"
        ],
        output_format="json",
        max_concurrent=3
    )
    
    return await process_batch_endpoint(request)

@app.get("/metrics")
async def get_metrics():
    """Endpoint de métricas Prometheus"""
    return {
        "service": "pdf_processor",
        "version": "2.0.0",
        "uptime": "running",
        "metrics_available": True
    }

@app.get("/governance/snapshots")
async def get_snapshots():
    """Retorna histórico de snapshots"""
    return {
        "snapshots": governance.get_snapshot_history(),
        "service": "pdf_processor"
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
        "max_file_size": pdf_processor.config.MAX_FILE_SIZE,
        "max_text_length": pdf_processor.config.MAX_TEXT_LENGTH,
        "supported_formats": ["pdf"]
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
        port=pdf_processor.config.SERVICE_PORT,
        log_level="info"
    )
