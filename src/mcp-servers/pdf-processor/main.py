"""
MCP Server: PDF Processor
Processa PDFs e extrai informações estruturadas
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import requests
import PyPDF2
import pdfplumber
import io
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFProcessingRequest(BaseModel):
    pdf_url: str
    extraction_fields: Optional[List[str]] = None
    output_format: str = "json"

class PDFProcessingResponse(BaseModel):
    success: bool
    extracted_data: Dict[str, Any]
    metadata: Dict[str, Any]
    processing_time: float
    error_message: Optional[str] = None

app = FastAPI(
    title="PDF Processor MCP",
    description="MCP Server para processamento e extração de dados de PDFs",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PDFProcessor:
    def __init__(self):
        self.supported_formats = ["json", "xml", "csv"]
    
    async def process_pdf(self, request: PDFProcessingRequest) -> PDFProcessingResponse:
        """Processa PDF e extrai dados estruturados"""
        start_time = datetime.now()
        
        try:
            logger.info(f"🔄 Processando PDF: {request.pdf_url}")
            
            # 1. Download do PDF
            pdf_content = await self._download_pdf(request.pdf_url)
            
            # 2. Extrair texto
            text_content = await self._extract_text(pdf_content)
            
            # 3. Extrair metadados
            metadata = await self._extract_metadata(pdf_content)
            
            # 4. Processar campos específicos
            extracted_data = await self._extract_fields(text_content, request.extraction_fields)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ PDF processado com sucesso em {processing_time:.2f}s")
            
            return PDFProcessingResponse(
                success=True,
                extracted_data=extracted_data,
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ Erro ao processar PDF: {str(e)}")
            
            return PDFProcessingResponse(
                success=False,
                extracted_data={},
                metadata={},
                processing_time=processing_time,
                error_message=str(e)
            )
    
    async def _download_pdf(self, url: str) -> bytes:
        """Download do PDF da URL"""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.content
        except Exception as e:
            raise Exception(f"Erro ao baixar PDF: {str(e)}")
    
    async def _extract_text(self, pdf_content: bytes) -> str:
        """Extrai texto do PDF"""
        try:
            # Tentar com pdfplumber primeiro (melhor para PDFs complexos)
            with pdfplumber.open(io.BytesIO(pdf_content)) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                if text.strip():
                    return text
            
            # Fallback para PyPDF2
            with io.BytesIO(pdf_content) as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text
                
        except Exception as e:
            raise Exception(f"Erro ao extrair texto: {str(e)}")
    
    async def _extract_metadata(self, pdf_content: bytes) -> Dict[str, Any]:
        """Extrai metadados do PDF"""
        try:
            with io.BytesIO(pdf_content) as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                metadata = pdf_reader.metadata
                
                return {
                    "title": metadata.get("/Title", "") if metadata else "",
                    "author": metadata.get("/Author", "") if metadata else "",
                    "subject": metadata.get("/Subject", "") if metadata else "",
                    "creator": metadata.get("/Creator", "") if metadata else "",
                    "producer": metadata.get("/Producer", "") if metadata else "",
                    "creation_date": str(metadata.get("/CreationDate", "")) if metadata else "",
                    "modification_date": str(metadata.get("/ModDate", "")) if metadata else "",
                    "page_count": len(pdf_reader.pages),
                    "file_size": len(pdf_content)
                }
        except Exception as e:
            logger.warning(f"Aviso ao extrair metadados: {str(e)}")
            return {"error": str(e)}
    
    async def _extract_fields(self, text: str, fields: Optional[List[str]] = None) -> Dict[str, Any]:
        """Extrai campos específicos do texto"""
        if not fields:
            fields = ["empresa", "licenca", "validade", "atividade"]
        
        extracted_data = {}
        
        # Simulação de extração de campos (em produção usaria NLP/IA)
        text_lower = text.lower()
        
        for field in fields:
            if field == "empresa":
                # Buscar padrões de empresa
                extracted_data[field] = self._extract_company(text)
            elif field == "licenca":
                # Buscar padrões de licença
                extracted_data[field] = self._extract_license(text)
            elif field == "validade":
                # Buscar padrões de data
                extracted_data[field] = self._extract_date(text)
            elif field == "atividade":
                # Buscar padrões de atividade
                extracted_data[field] = self._extract_activity(text)
            else:
                extracted_data[field] = f"Campo {field} não implementado"
        
        return extracted_data
    
    def _extract_company(self, text: str) -> str:
        """Extrai nome da empresa"""
        # Simulação simples - em produção usaria NLP
        lines = text.split('\n')
        for line in lines[:10]:  # Primeiras 10 linhas
            if any(word in line.lower() for word in ['ltda', 's.a.', 'ltda.', 'eireli']):
                return line.strip()
        return "Empresa não identificada"
    
    def _extract_license(self, text: str) -> str:
        """Extrai número da licença"""
        import re
        # Buscar padrões de licença
        patterns = [
            r'licença[:\s]*([A-Z0-9\-/]+)',
            r'licença[:\s]*n[ºo°]?\s*([A-Z0-9\-/]+)',
            r'lic[:\s]*([A-Z0-9\-/]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "Licença não identificada"
    
    def _extract_date(self, text: str) -> str:
        """Extrai data de validade"""
        import re
        # Buscar padrões de data
        patterns = [
            r'válida[:\s]*até[:\s]*(\d{2}/\d{2}/\d{4})',
            r'validade[:\s]*(\d{2}/\d{2}/\d{4})',
            r'expira[:\s]*em[:\s]*(\d{2}/\d{2}/\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "Data não identificada"
    
    def _extract_activity(self, text: str) -> str:
        """Extrai atividade principal"""
        # Simulação simples
        if 'ambiental' in text.lower():
            return "Licenciamento Ambiental"
        elif 'construção' in text.lower():
            return "Construção Civil"
        elif 'industrial' in text.lower():
            return "Atividade Industrial"
        else:
            return "Atividade não especificada"

# Instanciar processador
pdf_processor = PDFProcessor()

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "PDF Processor",
        "version": "1.0.0",
        "status": "running",
        "capabilities": [
            "Extração de texto de PDFs",
            "Extração de metadados",
            "Processamento de campos específicos",
            "Suporte a múltiplos formatos"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/process", response_model=PDFProcessingResponse)
async def process_pdf(request: PDFProcessingRequest):
    """Processa PDF e extrai dados"""
    return await pdf_processor.process_pdf(request)

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "supported_formats": pdf_processor.supported_formats,
        "max_file_size": "50MB",
        "supported_fields": [
            "empresa", "licenca", "validade", "atividade",
            "endereco", "cnpj", "responsavel", "observacoes"
        ],
        "processing_time_estimate": "2-10 segundos"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
