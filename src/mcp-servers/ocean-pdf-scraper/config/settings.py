"""
Configurações do Ocean PDF Scraper MCP Server
"""

import os
from pathlib import Path
from typing import Dict, Any

class OceanPDFConfig:
    """Configurações centralizadas do Ocean PDF Scraper"""
    
    # URLs e Endpoints
    BASE_URL = os.getenv("OCEAN_PDF_BASE_URL", "https://oceanofpdf.com")
    SEARCH_URL = f"{BASE_URL}/?s="
    
    # Diretórios
    DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "/app/_download"))
    VERIFIED_DIR = Path(os.getenv("VERIFIED_DIR", "/app/_download/verificados"))
    
    # Limites e Timeouts
    MAX_CONCURRENT_DOWNLOADS = int(os.getenv("MAX_CONCURRENT_DOWNLOADS", "5"))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
    DOWNLOAD_TIMEOUT = int(os.getenv("DOWNLOAD_TIMEOUT", "120"))
    
    # Configurações de Scraping
    MAX_RESULTS_PER_PAGE = 10
    DEFAULT_MAX_DOWNLOADS = 10
    DEFAULT_MAX_PAGES = 3
    
    # Headers para Requests
    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    
    # Configurações de Log
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configurações de Retry
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # segundos
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Retorna configurações como dicionário"""
        return {
            "base_url": cls.BASE_URL,
            "download_dir": str(cls.DOWNLOAD_DIR),
            "verified_dir": str(cls.VERIFIED_DIR),
            "max_concurrent_downloads": cls.MAX_CONCURRENT_DOWNLOADS,
            "request_timeout": cls.REQUEST_TIMEOUT,
            "download_timeout": cls.DOWNLOAD_TIMEOUT,
            "max_results_per_page": cls.MAX_RESULTS_PER_PAGE,
            "default_max_downloads": cls.DEFAULT_MAX_DOWNLOADS,
            "default_max_pages": cls.DEFAULT_MAX_PAGES,
            "log_level": cls.LOG_LEVEL,
            "max_retries": cls.MAX_RETRIES,
            "retry_delay": cls.RETRY_DELAY
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida se as configurações estão corretas"""
        try:
            # Verificar se diretórios existem ou podem ser criados
            cls.DOWNLOAD_DIR.mkdir(exist_ok=True)
            cls.VERIFIED_DIR.mkdir(exist_ok=True)
            
            # Verificar se valores numéricos são válidos
            assert cls.MAX_CONCURRENT_DOWNLOADS > 0
            assert cls.REQUEST_TIMEOUT > 0
            assert cls.DOWNLOAD_TIMEOUT > 0
            assert cls.MAX_RETRIES >= 0
            
            return True
        except Exception as e:
            print(f"Erro na validação de configuração: {e}")
            return False
