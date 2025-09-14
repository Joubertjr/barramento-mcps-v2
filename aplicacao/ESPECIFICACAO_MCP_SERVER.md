# 🚀 Especificação Técnica - MCP Server para Web Scraping de PDFs

## 📋 **Visão Geral do Projeto**

Este documento especifica o desenvolvimento de um **Model Context Protocol (MCP) Server** que expõe as funcionalidades de web scraping de PDFs do projeto JJJ_scraping como serviços reutilizáveis e integrados.

### **🎯 Objetivo**
Transformar as 5 implementações funcionais de scraping em um servidor MCP robusto que permita:
- Busca automatizada de PDFs por palavra-chave
- Download de PDFs com validação
- Gerenciamento de configurações
- Monitoramento de operações
- Integração com outros sistemas via MCP

---

## 🏗️ **Arquitetura do Sistema**

### **Estrutura de Diretórios**
```
aplicacao/
├── mcp_server/
│   ├── __init__.py
│   ├── server.py                 # Servidor MCP principal
│   ├── tools/                    # Tools MCP
│   │   ├── __init__.py
│   │   ├── pdf_search.py         # Busca de PDFs
│   │   ├── pdf_download.py       # Download de PDFs
│   │   ├── pdf_management.py     # Gerenciamento de PDFs
│   │   └── system_monitor.py     # Monitoramento do sistema
│   ├── core/                     # Lógica central
│   │   ├── __init__.py
│   │   ├── scraper_engine.py     # Motor de scraping
│   │   ├── config_manager.py     # Gerenciador de configurações
│   │   └── logger.py             # Sistema de logs
│   ├── implementations/          # Implementações de scraping
│   │   ├── __init__.py
│   │   ├── python_pure.py        # Python puro
│   │   ├── selenium_scraper.py   # Selenium
│   │   ├── crawl4ai_scraper.py   # Crawl4AI
│   │   └── docker_scraper.py     # Docker
│   ├── config/                   # Configurações
│   │   ├── mcp_config.json       # Configurações do MCP
│   │   ├── scraper_config.json   # Configurações de scraping
│   │   └── logging_config.json   # Configurações de logs
│   ├── tests/                    # Testes
│   │   ├── __init__.py
│   │   ├── test_server.py
│   │   ├── test_tools.py
│   │   └── test_scrapers.py
│   └── docs/                     # Documentação
│       ├── API.md
│       ├── DEPLOYMENT.md
│       └── TROUBLESHOOTING.md
├── logs/                         # Logs do sistema
├── downloads/                    # PDFs baixados
└── configuracoes/                # Configurações existentes
```

---

## 🛠️ **Especificação Técnica Detalhada**

### **1. Servidor MCP Principal (`server.py`)**

```python
"""
Servidor MCP principal que expõe as funcionalidades de scraping
"""

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource, Tool, TextContent, ImageContent, EmbeddedResource
)

class PDFScrapingMCPServer:
    """
    Servidor MCP para funcionalidades de web scraping de PDFs
    """
    
    def __init__(self):
        self.server = Server("pdf-scraping-server")
        self.setup_tools()
        self.setup_resources()
    
    def setup_tools(self):
        """Configurar todas as tools disponíveis"""
        pass
    
    def setup_resources(self):
        """Configurar recursos disponíveis"""
        pass
```

### **2. Tools MCP Especificadas**

#### **2.1 Tool: `search_pdfs`**
```json
{
  "name": "search_pdfs",
  "description": "Busca PDFs no Ocean of PDF por palavra-chave",
  "inputSchema": {
    "type": "object",
    "properties": {
      "keyword": {
        "type": "string",
        "description": "Palavra-chave para busca"
      },
      "max_results": {
        "type": "integer",
        "description": "Número máximo de resultados (padrão: 10)",
        "default": 10
      },
      "scraper_type": {
        "type": "string",
        "enum": ["python_pure", "selenium", "crawl4ai", "docker", "auto"],
        "description": "Tipo de scraper a usar (padrão: auto)",
        "default": "auto"
      }
    },
    "required": ["keyword"]
  }
}
```

#### **2.2 Tool: `download_pdf`**
```json
{
  "name": "download_pdf",
  "description": "Baixa um PDF específico do Ocean of PDF",
  "inputSchema": {
    "type": "object",
    "properties": {
      "pdf_url": {
        "type": "string",
        "description": "URL do PDF para download"
      },
      "filename": {
        "type": "string",
        "description": "Nome do arquivo (opcional)"
      },
      "download_dir": {
        "type": "string",
        "description": "Diretório de download (padrão: ./downloads)",
        "default": "./downloads"
      },
      "scraper_type": {
        "type": "string",
        "enum": ["python_pure", "selenium", "crawl4ai", "docker", "auto"],
        "description": "Tipo de scraper a usar",
        "default": "auto"
      }
    },
    "required": ["pdf_url"]
  }
}
```

#### **2.3 Tool: `list_downloaded_pdfs`**
```json
{
  "name": "list_downloaded_pdfs",
  "description": "Lista todos os PDFs já baixados",
  "inputSchema": {
    "type": "object",
    "properties": {
      "download_dir": {
        "type": "string",
        "description": "Diretório para listar (padrão: ./downloads)",
        "default": "./downloads"
      },
      "include_metadata": {
        "type": "boolean",
        "description": "Incluir metadados dos arquivos",
        "default": true
      }
    }
  }
}
```

#### **2.4 Tool: `get_scraping_status`**
```json
{
  "name": "get_scraping_status",
  "description": "Obtém status atual do sistema de scraping",
  "inputSchema": {
    "type": "object",
    "properties": {
      "include_logs": {
        "type": "boolean",
        "description": "Incluir logs recentes",
        "default": false
      },
      "log_level": {
        "type": "string",
        "enum": ["DEBUG", "INFO", "WARNING", "ERROR"],
        "description": "Nível de log para incluir",
        "default": "INFO"
      }
    }
  }
}
```

#### **2.5 Tool: `configure_scraping`**
```json
{
  "name": "configure_scraping",
  "description": "Configura parâmetros do sistema de scraping",
  "inputSchema": {
    "type": "object",
    "properties": {
      "default_scraper": {
        "type": "string",
        "enum": ["python_pure", "selenium", "crawl4ai", "docker"],
        "description": "Scraper padrão a usar"
      },
      "timeout": {
        "type": "integer",
        "description": "Timeout em segundos para operações",
        "default": 30
      },
      "max_retries": {
        "type": "integer",
        "description": "Número máximo de tentativas",
        "default": 3
      },
      "download_dir": {
        "type": "string",
        "description": "Diretório padrão de downloads"
      },
      "user_agent": {
        "type": "string",
        "description": "User-Agent personalizado"
      }
    }
  }
}
```

### **3. Motor de Scraping (`scraper_engine.py`)**

```python
"""
Motor central que gerencia as diferentes implementações de scraping
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum

class ScraperType(Enum):
    PYTHON_PURE = "python_pure"
    SELENIUM = "selenium"
    CRAWL4AI = "crawl4ai"
    DOCKER = "docker"
    AUTO = "auto"

@dataclass
class SearchResult:
    title: str
    url: str
    description: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class DownloadResult:
    success: bool
    filepath: Optional[str] = None
    filename: Optional[str] = None
    size: Optional[int] = None
    error: Optional[str] = None

class BaseScraper(ABC):
    """Interface base para todos os scrapers"""
    
    @abstractmethod
    async def search_pdfs(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        """Busca PDFs por palavra-chave"""
        pass
    
    @abstractmethod
    async def download_pdf(self, pdf_url: str, filename: Optional[str] = None, 
                          download_dir: str = "./downloads") -> DownloadResult:
        """Baixa um PDF específico"""
        pass
    
    @abstractmethod
    async def get_status(self) -> Dict[str, Any]:
        """Obtém status do scraper"""
        pass

class ScraperEngine:
    """
    Motor central que gerencia e executa os diferentes scrapers
    """
    
    def __init__(self):
        self.scrapers: Dict[ScraperType, BaseScraper] = {}
        self.default_scraper = ScraperType.AUTO
        self.config = {}
    
    def register_scraper(self, scraper_type: ScraperType, scraper: BaseScraper):
        """Registra um novo scraper"""
        self.scrapers[scraper_type] = scraper
    
    async def search_pdfs(self, keyword: str, max_results: int = 10, 
                         scraper_type: ScraperType = ScraperType.AUTO) -> List[SearchResult]:
        """Busca PDFs usando o scraper especificado"""
        scraper = self._get_scraper(scraper_type)
        return await scraper.search_pdfs(keyword, max_results)
    
    async def download_pdf(self, pdf_url: str, filename: Optional[str] = None,
                          download_dir: str = "./downloads", 
                          scraper_type: ScraperType = ScraperType.AUTO) -> DownloadResult:
        """Baixa PDF usando o scraper especificado"""
        scraper = self._get_scraper(scraper_type)
        return await scraper.download_pdf(pdf_url, filename, download_dir)
    
    def _get_scraper(self, scraper_type: ScraperType) -> BaseScraper:
        """Obtém o scraper apropriado"""
        if scraper_type == ScraperType.AUTO:
            # Lógica para escolher o melhor scraper automaticamente
            scraper_type = self._select_best_scraper()
        
        if scraper_type not in self.scrapers:
            raise ValueError(f"Scraper {scraper_type} não registrado")
        
        return self.scrapers[scraper_type]
    
    def _select_best_scraper(self) -> ScraperType:
        """Seleciona o melhor scraper baseado em critérios"""
        # Implementar lógica de seleção automática
        return ScraperType.PYTHON_PURE
```

### **4. Implementações de Scraping**

#### **4.1 Python Pure Scraper (`python_pure.py`)**
```python
"""
Implementação usando Python puro (requests + BeautifulSoup)
Baseada no ocean_pdf_python.py existente
"""

import aiohttp
import aiofiles
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
from typing import List, Optional
import re
from pathlib import Path

class PythonPureScraper(BaseScraper):
    """Scraper usando Python puro"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    async def search_pdfs(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        """Busca PDFs usando Python puro"""
        # Implementar baseado no ocean_pdf_python.py
        pass
    
    async def download_pdf(self, pdf_url: str, filename: Optional[str] = None,
                          download_dir: str = "./downloads") -> DownloadResult:
        """Baixa PDF usando Python puro"""
        # Implementar baseado no ocean_pdf_python.py
        pass
    
    async def get_status(self) -> Dict[str, Any]:
        """Status do scraper Python puro"""
        return {
            "type": "python_pure",
            "status": "active",
            "capabilities": ["search", "download"],
            "dependencies": ["aiohttp", "beautifulsoup4"]
        }
```

#### **4.2 Selenium Scraper (`selenium_scraper.py`)**
```python
"""
Implementação usando Selenium
Baseada no ocean_pdf_selenium.py existente
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from typing import List, Optional

class SeleniumScraper(BaseScraper):
    """Scraper usando Selenium"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.driver = None
        self._setup_driver()
    
    def _setup_driver(self):
        """Configura o driver do Selenium"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        self.driver = webdriver.Chrome(options=chrome_options)
    
    async def search_pdfs(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        """Busca PDFs usando Selenium"""
        # Implementar baseado no ocean_pdf_selenium.py
        pass
    
    async def download_pdf(self, pdf_url: str, filename: Optional[str] = None,
                          download_dir: str = "./downloads") -> DownloadResult:
        """Baixa PDF usando Selenium"""
        # Implementar baseado no ocean_pdf_selenium.py
        pass
    
    async def get_status(self) -> Dict[str, Any]:
        """Status do scraper Selenium"""
        return {
            "type": "selenium",
            "status": "active",
            "capabilities": ["search", "download", "javascript_support"],
            "dependencies": ["selenium", "webdriver-manager"]
        }
    
    def __del__(self):
        """Cleanup do driver"""
        if self.driver:
            self.driver.quit()
```

### **5. Gerenciador de Configurações (`config_manager.py`)**

```python
"""
Gerenciador central de configurações do sistema
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class ScrapingConfig:
    default_scraper: str = "auto"
    timeout: int = 30
    max_retries: int = 3
    download_dir: str = "./downloads"
    user_agent: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    max_concurrent_downloads: int = 3
    delay_between_requests: float = 1.0

@dataclass
class MCPConfig:
    server_name: str = "pdf-scraping-server"
    version: str = "1.0.0"
    log_level: str = "INFO"
    enable_metrics: bool = True
    metrics_port: int = 8080

class ConfigManager:
    """Gerenciador de configurações"""
    
    def __init__(self, config_dir: str = "./aplicacao/config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        self.scraping_config = ScrapingConfig()
        self.mcp_config = MCPConfig()
        
        self.load_configs()
    
    def load_configs(self):
        """Carrega configurações dos arquivos"""
        # Carregar configuração de scraping
        scraping_config_file = self.config_dir / "scraper_config.json"
        if scraping_config_file.exists():
            with open(scraping_config_file, 'r') as f:
                data = json.load(f)
                self.scraping_config = ScrapingConfig(**data)
        
        # Carregar configuração do MCP
        mcp_config_file = self.config_dir / "mcp_config.json"
        if mcp_config_file.exists():
            with open(mcp_config_file, 'r') as f:
                data = json.load(f)
                self.mcp_config = MCPConfig(**data)
    
    def save_configs(self):
        """Salva configurações nos arquivos"""
        # Salvar configuração de scraping
        scraping_config_file = self.config_dir / "scraper_config.json"
        with open(scraping_config_file, 'w') as f:
            json.dump(asdict(self.scraping_config), f, indent=2)
        
        # Salvar configuração do MCP
        mcp_config_file = self.config_dir / "mcp_config.json"
        with open(mcp_config_file, 'w') as f:
            json.dump(asdict(self.mcp_config), f, indent=2)
    
    def update_scraping_config(self, **kwargs):
        """Atualiza configuração de scraping"""
        for key, value in kwargs.items():
            if hasattr(self.scraping_config, key):
                setattr(self.scraping_config, key, value)
        self.save_configs()
    
    def get_config(self, config_type: str) -> Dict[str, Any]:
        """Obtém configuração específica"""
        if config_type == "scraping":
            return asdict(self.scraping_config)
        elif config_type == "mcp":
            return asdict(self.mcp_config)
        else:
            raise ValueError(f"Tipo de configuração inválido: {config_type}")
```

### **6. Sistema de Logs (`logger.py`)**

```python
"""
Sistema de logs centralizado para o MCP Server
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class LogEntry:
    timestamp: str
    level: str
    message: str
    module: str
    operation: str
    metadata: Optional[Dict[str, Any]] = None

class MCPServerLogger:
    """Logger centralizado para o MCP Server"""
    
    def __init__(self, log_dir: str = "./aplicacao/logs", log_level: str = "INFO"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger("mcp_server")
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Configura handlers de log"""
        # Handler para arquivo
        file_handler = logging.FileHandler(
            self.log_dir / f"mcp_server_{datetime.now().strftime('%Y%m%d')}.log"
        )
        file_handler.setLevel(logging.DEBUG)
        
        # Handler para console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log_operation(self, level: str, operation: str, message: str, 
                     module: str = "mcp_server", metadata: Optional[Dict[str, Any]] = None):
        """Log de operação específica"""
        log_entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            level=level,
            message=message,
            module=module,
            operation=operation,
            metadata=metadata
        )
        
        # Log estruturado
        self.logger.log(
            getattr(logging, level.upper()),
            json.dumps(asdict(log_entry), ensure_ascii=False)
        )
    
    def log_search(self, keyword: str, results_count: int, scraper_type: str):
        """Log específico para operações de busca"""
        self.log_operation(
            "INFO",
            "search_pdfs",
            f"Busca realizada: '{keyword}' - {results_count} resultados",
            "pdf_search",
            {"keyword": keyword, "results_count": results_count, "scraper_type": scraper_type}
        )
    
    def log_download(self, pdf_url: str, success: bool, filename: Optional[str] = None, 
                    error: Optional[str] = None):
        """Log específico para operações de download"""
        level = "INFO" if success else "ERROR"
        message = f"Download {'concluído' if success else 'falhou'}: {filename or pdf_url}"
        
        metadata = {
            "pdf_url": pdf_url,
            "success": success,
            "filename": filename,
            "error": error
        }
        
        self.log_operation(level, "download_pdf", message, "pdf_download", metadata)
```

---

## 🧪 **Especificação de Testes**

### **1. Testes Unitários**

#### **1.1 Teste do Servidor MCP (`test_server.py`)**
```python
"""
Testes unitários para o servidor MCP
"""

import pytest
import asyncio
from unittest.mock import Mock, patch
from aplicacao.mcp_server.server import PDFScrapingMCPServer

class TestPDFScrapingMCPServer:
    """Testes para o servidor MCP"""
    
    @pytest.fixture
    def server(self):
        """Fixture para o servidor MCP"""
        return PDFScrapingMCPServer()
    
    @pytest.mark.asyncio
    async def test_server_initialization(self, server):
        """Testa inicialização do servidor"""
        assert server.server is not None
        assert server.server.name == "pdf-scraping-server"
    
    @pytest.mark.asyncio
    async def test_tools_registration(self, server):
        """Testa registro das tools"""
        tools = server.server.list_tools()
        expected_tools = [
            "search_pdfs",
            "download_pdf", 
            "list_downloaded_pdfs",
            "get_scraping_status",
            "configure_scraping"
        ]
        
        for tool_name in expected_tools:
            assert any(tool.name == tool_name for tool in tools)
```

#### **1.2 Teste das Tools (`test_tools.py`)**
```python
"""
Testes unitários para as tools MCP
"""

import pytest
from unittest.mock import Mock, patch
from aplicacao.mcp_server.tools.pdf_search import SearchPDFsTool

class TestSearchPDFsTool:
    """Testes para a tool de busca de PDFs"""
    
    @pytest.fixture
    def tool(self):
        """Fixture para a tool"""
        return SearchPDFsTool()
    
    @pytest.mark.asyncio
    async def test_search_pdfs_success(self, tool):
        """Testa busca bem-sucedida de PDFs"""
        with patch('aplicacao.mcp_server.core.scraper_engine.ScraperEngine') as mock_engine:
            mock_engine.search_pdfs.return_value = [
                {"title": "Test PDF", "url": "http://example.com/test.pdf"}
            ]
            
            result = await tool.execute({"keyword": "test"})
            
            assert result.success is True
            assert len(result.results) == 1
            assert result.results[0]["title"] == "Test PDF"
    
    @pytest.mark.asyncio
    async def test_search_pdfs_invalid_keyword(self, tool):
        """Testa busca com palavra-chave inválida"""
        result = await tool.execute({"keyword": ""})
        
        assert result.success is False
        assert "palavra-chave" in result.error.lower()
```

#### **1.3 Teste dos Scrapers (`test_scrapers.py`)**
```python
"""
Testes unitários para os scrapers
"""

import pytest
from unittest.mock import Mock, patch
from aplicacao.mcp_server.implementations.python_pure import PythonPureScraper

class TestPythonPureScraper:
    """Testes para o scraper Python puro"""
    
    @pytest.fixture
    def scraper(self):
        """Fixture para o scraper"""
        return PythonPureScraper()
    
    @pytest.mark.asyncio
    async def test_search_pdfs(self, scraper):
        """Testa busca de PDFs"""
        with patch('aiohttp.ClientSession') as mock_session:
            # Mock da resposta HTTP
            mock_response = Mock()
            mock_response.status = 200
            mock_response.text.return_value = "<html>...</html>"
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            results = await scraper.search_pdfs("data science")
            
            assert isinstance(results, list)
    
    @pytest.mark.asyncio
    async def test_download_pdf(self, scraper):
        """Testa download de PDF"""
        with patch('aiohttp.ClientSession') as mock_session:
            # Mock da resposta HTTP
            mock_response = Mock()
            mock_response.status = 200
            mock_response.headers = {"content-type": "application/pdf"}
            mock_response.content.iter_chunked.return_value = [b"PDF content"]
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            result = await scraper.download_pdf("http://example.com/test.pdf")
            
            assert result.success is True
            assert result.filename is not None
```

### **2. Testes de Integração**

#### **2.1 Teste de Integração Completa**
```python
"""
Testes de integração para o sistema completo
"""

import pytest
import asyncio
from aplicacao.mcp_server.server import PDFScrapingMCPServer

class TestIntegration:
    """Testes de integração"""
    
    @pytest.mark.asyncio
    async def test_full_workflow(self):
        """Testa workflow completo: busca -> download"""
        server = PDFScrapingMCPServer()
        
        # 1. Buscar PDFs
        search_result = await server.search_pdfs("data science", max_results=1)
        assert search_result.success is True
        assert len(search_result.results) > 0
        
        # 2. Baixar primeiro resultado
        pdf_url = search_result.results[0]["url"]
        download_result = await server.download_pdf(pdf_url)
        assert download_result.success is True
        assert download_result.filename is not None
```

---

## 📦 **Dependências e Requisitos**

### **1. Dependências Python**
```txt
# requirements_mcp_server.txt

# MCP Framework
mcp>=1.0.0

# Web Scraping
aiohttp>=3.8.0
aiofiles>=23.0.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
selenium>=4.15.0
webdriver-manager>=4.0.0
crawl4ai>=0.7.0

# Async Support
asyncio-mqtt>=0.13.0

# Configuration
pydantic>=2.0.0
python-dotenv>=1.0.0

# Logging
structlog>=23.0.0

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0
pytest-mock>=3.11.0

# Development
black>=23.0.0
flake8>=6.0.0
mypy>=1.5.0
```

### **2. Dependências do Sistema**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y \
    python3.13 \
    python3.13-venv \
    python3.13-dev \
    chromium-browser \
    chromium-chromedriver

# macOS
brew install python@3.13
brew install chromedriver

# Docker
docker pull unclecode/crawl4ai:latest
```

---

## 🚀 **Guia de Implementação**

### **Fase 1: Estrutura Base (Semana 1)**
1. **Criar estrutura de diretórios**
2. **Implementar servidor MCP básico**
3. **Configurar sistema de logs**
4. **Implementar gerenciador de configurações**

### **Fase 2: Core Engine (Semana 2)**
1. **Implementar motor de scraping**
2. **Criar interface base para scrapers**
3. **Implementar scraper Python puro**
4. **Implementar scraper Selenium**

### **Fase 3: Tools MCP (Semana 3)**
1. **Implementar tool `search_pdfs`**
2. **Implementar tool `download_pdf`**
3. **Implementar tool `list_downloaded_pdfs`**
4. **Implementar tool `get_scraping_status`**

### **Fase 4: Configuração e Monitoramento (Semana 4)**
1. **Implementar tool `configure_scraping`**
2. **Adicionar sistema de métricas**
3. **Implementar health checks**
4. **Criar documentação da API**

### **Fase 5: Testes e Documentação (Semana 5)**
1. **Implementar testes unitários**
2. **Implementar testes de integração**
3. **Criar documentação completa**
4. **Preparar para deploy**

---

## 📚 **Documentação Adicional**

### **1. API Documentation (`docs/API.md`)**
- Especificação completa de todas as tools
- Exemplos de uso
- Códigos de erro
- Rate limiting

### **2. Deployment Guide (`docs/DEPLOYMENT.md`)**
- Instalação em diferentes ambientes
- Configuração de Docker
- Configuração de produção
- Monitoramento e logs

### **3. Troubleshooting (`docs/TROUBLESHOOTING.md`)**
- Problemas comuns e soluções
- Debug de scrapers
- Configuração de proxies
- Resolução de conflitos

---

## 🎯 **Critérios de Aceitação**

### **Funcionalidades Obrigatórias**
- ✅ Servidor MCP funcional
- ✅ 5 tools implementadas
- ✅ 4 scrapers funcionais
- ✅ Sistema de logs
- ✅ Gerenciamento de configurações
- ✅ Testes unitários (cobertura > 80%)
- ✅ Testes de integração
- ✅ Documentação completa

### **Funcionalidades Desejáveis**
- 🔄 Sistema de métricas
- 🔄 Health checks
- 🔄 Rate limiting
- 🔄 Cache de resultados
- 🔄 Suporte a proxies
- 🔄 Interface web de monitoramento

### **Métricas de Qualidade**
- **Cobertura de testes**: > 80%
- **Tempo de resposta**: < 5 segundos para busca
- **Disponibilidade**: > 99%
- **Documentação**: 100% das APIs documentadas

---

## 📞 **Suporte e Contato**

Para dúvidas sobre esta especificação:
- **Documentação**: Consulte os arquivos em `docs/`
- **Issues**: Reporte problemas via GitHub Issues
- **Discussões**: Use GitHub Discussions para dúvidas

---

**📝 Esta especificação deve ser seguida rigorosamente para garantir a qualidade e consistência do MCP Server de Web Scraping de PDFs.**

