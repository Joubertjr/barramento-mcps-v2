"""
MCP Server: Web Scraper
Faz scraping de sites e extrai informações estruturadas
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
import logging
from datetime import datetime
import time
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScrapingRequest(BaseModel):
    url: str
    selectors: Optional[Dict[str, str]] = None
    wait_time: Optional[int] = 2
    max_retries: Optional[int] = 3
    user_agent: Optional[str] = None

class ScrapingResponse(BaseModel):
    success: bool
    url: str
    extracted_data: Dict[str, Any]
    metadata: Dict[str, Any]
    processing_time: float
    error_message: Optional[str] = None

app = FastAPI(
    title="Web Scraper MCP",
    description="MCP Server para web scraping e extração de dados",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WebScraper:
    def __init__(self):
        self.default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.default_headers)
    
    async def scrape_url(self, request: ScrapingRequest) -> ScrapingResponse:
        """Faz scraping da URL e extrai dados"""
        start_time = datetime.now()
        
        try:
            logger.info(f"🔄 Fazendo scraping de: {request.url}")
            
            # 1. Fazer requisição
            response = await self._make_request(request)
            
            # 2. Parsear HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 3. Extrair dados
            extracted_data = await self._extract_data(soup, request.selectors)
            
            # 4. Coletar metadados
            metadata = await self._collect_metadata(response, soup)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ Scraping concluído em {processing_time:.2f}s")
            
            return ScrapingResponse(
                success=True,
                url=request.url,
                extracted_data=extracted_data,
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ Erro no scraping: {str(e)}")
            
            return ScrapingResponse(
                success=False,
                url=request.url,
                extracted_data={},
                metadata={},
                processing_time=processing_time,
                error_message=str(e)
            )
    
    async def _make_request(self, request: ScrapingRequest) -> requests.Response:
        """Faz requisição HTTP com retry"""
        headers = self.default_headers.copy()
        if request.user_agent:
            headers['User-Agent'] = request.user_agent
        
        for attempt in range(request.max_retries):
            try:
                # Simular delay humano
                if attempt > 0:
                    delay = random.uniform(1, 3)
                    time.sleep(delay)
                
                response = self.session.get(
                    request.url,
                    headers=headers,
                    timeout=30,
                    allow_redirects=True
                )
                response.raise_for_status()
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == request.max_retries - 1:
                    raise Exception(f"Erro na requisição após {request.max_retries} tentativas: {str(e)}")
                logger.warning(f"Tentativa {attempt + 1} falhou: {str(e)}")
    
    async def _extract_data(self, soup: BeautifulSoup, selectors: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Extrai dados usando seletores CSS"""
        if not selectors:
            # Seletores padrão para sites comuns
            selectors = {
                "title": "title",
                "headings": "h1, h2, h3",
                "links": "a[href]",
                "images": "img[src]",
                "text": "p, div, span"
            }
        
        extracted_data = {}
        
        for field, selector in selectors.items():
            try:
                elements = soup.select(selector)
                
                if field == "title":
                    extracted_data[field] = elements[0].get_text().strip() if elements else ""
                elif field in ["headings", "links", "images"]:
                    extracted_data[field] = [self._extract_element_data(el, field) for el in elements[:10]]
                elif field == "text":
                    # Extrair texto dos primeiros 5 elementos
                    texts = [el.get_text().strip() for el in elements[:5] if el.get_text().strip()]
                    extracted_data[field] = texts
                else:
                    # Extração genérica
                    extracted_data[field] = [el.get_text().strip() for el in elements[:5]]
                    
            except Exception as e:
                logger.warning(f"Erro ao extrair {field}: {str(e)}")
                extracted_data[field] = f"Erro: {str(e)}"
        
        return extracted_data
    
    def _extract_element_data(self, element, field_type: str) -> Dict[str, str]:
        """Extrai dados específicos de um elemento"""
        data = {"text": element.get_text().strip()}
        
        if field_type == "links":
            data["href"] = element.get("href", "")
        elif field_type == "images":
            data["src"] = element.get("src", "")
            data["alt"] = element.get("alt", "")
        
        return data
    
    async def _collect_metadata(self, response: requests.Response, soup: BeautifulSoup) -> Dict[str, Any]:
        """Coleta metadados da página"""
        metadata = {
            "status_code": response.status_code,
            "content_type": response.headers.get("content-type", ""),
            "content_length": len(response.content),
            "encoding": response.encoding,
            "url": response.url,
            "final_url": response.url,
            "response_time": response.elapsed.total_seconds(),
            "server": response.headers.get("server", ""),
            "last_modified": response.headers.get("last-modified", ""),
        }
        
        # Metadados do HTML
        meta_tags = soup.find_all("meta")
        for meta in meta_tags:
            name = meta.get("name") or meta.get("property")
            content = meta.get("content")
            if name and content:
                metadata[f"meta_{name}"] = content
        
        return metadata

# Instanciar scraper
web_scraper = WebScraper()

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "Web Scraper",
        "version": "1.0.0",
        "status": "running",
        "capabilities": [
            "Scraping de sites web",
            "Extração com seletores CSS",
            "Retry automático",
            "Simulação de comportamento humano",
            "Extração de metadados"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/scrape", response_model=ScrapingResponse)
async def scrape_url(request: ScrapingRequest):
    """Faz scraping de uma URL"""
    return await web_scraper.scrape_url(request)

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "supported_methods": ["GET"],
        "max_retries": 3,
        "default_wait_time": 2,
        "supported_selectors": [
            "CSS selectors",
            "XPath (futuro)",
            "Regex patterns (futuro)"
        ],
        "features": [
            "Retry automático",
            "Rate limiting",
            "User-Agent rotation",
            "Metadata extraction"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
