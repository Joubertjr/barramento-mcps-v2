"""
Configurações do Workflow Orchestrator
"""

import os
from typing import Dict, Any

class WorkflowConfig:
    """Configurações centralizadas do Workflow Orchestrator"""
    
    # Configurações do Serviço
    SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8080"))
    SERVICE_NAME = os.getenv("SERVICE_NAME", "workflow_orchestrator")
    SERVICE_VERSION = os.getenv("SERVICE_VERSION", "2.0.0")
    
    # Configurações de Workflow
    MAX_CONCURRENT_WORKFLOWS = int(os.getenv("MAX_CONCURRENT_WORKFLOWS", "10"))
    MAX_STEPS_PER_WORKFLOW = int(os.getenv("MAX_STEPS_PER_WORKFLOW", "20"))
    DEFAULT_STEP_TIMEOUT = int(os.getenv("DEFAULT_STEP_TIMEOUT", "300"))  # 5 minutos
    DEFAULT_RETRY_COUNT = int(os.getenv("DEFAULT_RETRY_COUNT", "3"))
    
    # Configurações de Execução
    PARALLEL_EXECUTION_DEFAULT = os.getenv("PARALLEL_EXECUTION_DEFAULT", "true").lower() == "true"
    MAX_CONCURRENT_STEPS = int(os.getenv("MAX_CONCURRENT_STEPS", "5"))
    WORKFLOW_TIMEOUT = int(os.getenv("WORKFLOW_TIMEOUT", "1800"))  # 30 minutos
    
    # URLs dos MCPs
    MCP_URLS = {
        "ocean_pdf_scraper": os.getenv("OCEAN_PDF_SCRAPER_URL", "http://localhost:8094"),
        "pdf_processor": os.getenv("PDF_PROCESSOR_URL", "http://localhost:8000"),
        "web_scraper": os.getenv("WEB_SCRAPER_URL", "http://localhost:8001"),
        "markdown_processor": os.getenv("MARKDOWN_PROCESSOR_URL", "http://localhost:8002"),
        "data_validator": os.getenv("DATA_VALIDATOR_URL", "http://localhost:8003")
    }
    
    # Configurações de Log
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configurações de Observabilidade
    METRICS_PORT = int(os.getenv("METRICS_PORT", "8100"))
    ENABLE_TRACING = os.getenv("ENABLE_TRACING", "true").lower() == "true"
    
    # Configurações de Governança
    ENABLE_GOVERNANCE = os.getenv("ENABLE_GOVERNANCE", "true").lower() == "true"
    AUTO_SNAPSHOT = os.getenv("AUTO_SNAPSHOT", "true").lower() == "true"
    
    # Configurações específicas para Data Science
    DATA_SCIENCE_WORKFLOW = {
        "default_extraction_fields": [
            "title", "author", "summary", "keywords",
            "data_science_topics", "programming_languages", "tools_frameworks"
        ],
        "default_max_downloads": 10,
        "default_max_pages": 3,
        "default_max_concurrent_processing": 3
    }
    
    # Configurações de Análise
    ANALYSIS_CONFIG = {
        "max_analysis_files": 100,
        "top_items_limit": 10,
        "include_aggregated_stats": True,
        "generate_reports": True
    }
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Retorna configurações como dicionário"""
        return {
            "service_port": cls.SERVICE_PORT,
            "service_name": cls.SERVICE_NAME,
            "service_version": cls.SERVICE_VERSION,
            "max_concurrent_workflows": cls.MAX_CONCURRENT_WORKFLOWS,
            "max_steps_per_workflow": cls.MAX_STEPS_PER_WORKFLOW,
            "default_step_timeout": cls.DEFAULT_STEP_TIMEOUT,
            "default_retry_count": cls.DEFAULT_RETRY_COUNT,
            "parallel_execution_default": cls.PARALLEL_EXECUTION_DEFAULT,
            "max_concurrent_steps": cls.MAX_CONCURRENT_STEPS,
            "workflow_timeout": cls.WORKFLOW_TIMEOUT,
            "mcp_urls": cls.MCP_URLS,
            "log_level": cls.LOG_LEVEL,
            "metrics_port": cls.METRICS_PORT,
            "enable_tracing": cls.ENABLE_TRACING,
            "enable_governance": cls.ENABLE_GOVERNANCE,
            "auto_snapshot": cls.AUTO_SNAPSHOT,
            "data_science_workflow": cls.DATA_SCIENCE_WORKFLOW,
            "analysis_config": cls.ANALYSIS_CONFIG
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida se as configurações estão corretas"""
        try:
            # Verificar se valores numéricos são válidos
            assert cls.SERVICE_PORT > 0 and cls.SERVICE_PORT < 65536
            assert cls.MAX_CONCURRENT_WORKFLOWS > 0
            assert cls.MAX_STEPS_PER_WORKFLOW > 0
            assert cls.DEFAULT_STEP_TIMEOUT > 0
            assert cls.DEFAULT_RETRY_COUNT >= 0
            assert cls.MAX_CONCURRENT_STEPS > 0
            assert cls.WORKFLOW_TIMEOUT > 0
            
            # Verificar URLs dos MCPs
            for mcp_name, url in cls.MCP_URLS.items():
                assert url.startswith("http://") or url.startswith("https://")
            
            return True
        except Exception as e:
            print(f"Erro na validação de configuração: {e}")
            return False
    
    @classmethod
    def get_mcp_url(cls, mcp_type: str) -> str:
        """Retorna URL de um MCP específico"""
        return cls.MCP_URLS.get(mcp_type, "")
    
    @classmethod
    def is_mcp_available(cls, mcp_type: str) -> bool:
        """Verifica se um MCP está configurado"""
        return mcp_type in cls.MCP_URLS
