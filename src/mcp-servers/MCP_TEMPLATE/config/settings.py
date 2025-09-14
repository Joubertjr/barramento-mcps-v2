"""
Configurações do MCP Template Server
"""

import os
from typing import Dict, Any

class MCPConfig:
    """Configurações centralizadas do MCP Template"""
    
    # Configurações do Serviço
    SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8000"))
    SERVICE_NAME = os.getenv("SERVICE_NAME", "mcp_template")
    SERVICE_VERSION = os.getenv("SERVICE_VERSION", "1.0.0")
    
    # Configurações de Processamento
    MAX_PROCESSING_TIME = int(os.getenv("MAX_PROCESSING_TIME", "30"))
    MAX_DATA_SIZE = int(os.getenv("MAX_DATA_SIZE", "10485760"))  # 10MB
    MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "10"))
    
    # Configurações de Log
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configurações de Observabilidade
    METRICS_PORT = int(os.getenv("METRICS_PORT", "8095"))
    ENABLE_TRACING = os.getenv("ENABLE_TRACING", "true").lower() == "true"
    
    # Configurações de Governança
    ENABLE_GOVERNANCE = os.getenv("ENABLE_GOVERNANCE", "true").lower() == "true"
    AUTO_SNAPSHOT = os.getenv("AUTO_SNAPSHOT", "true").lower() == "true"
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Retorna configurações como dicionário"""
        return {
            "service_port": cls.SERVICE_PORT,
            "service_name": cls.SERVICE_NAME,
            "service_version": cls.SERVICE_VERSION,
            "max_processing_time": cls.MAX_PROCESSING_TIME,
            "max_data_size": cls.MAX_DATA_SIZE,
            "max_concurrent_requests": cls.MAX_CONCURRENT_REQUESTS,
            "log_level": cls.LOG_LEVEL,
            "metrics_port": cls.METRICS_PORT,
            "enable_tracing": cls.ENABLE_TRACING,
            "enable_governance": cls.ENABLE_GOVERNANCE,
            "auto_snapshot": cls.AUTO_SNAPSHOT
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida se as configurações estão corretas"""
        try:
            # Verificar se valores numéricos são válidos
            assert cls.SERVICE_PORT > 0 and cls.SERVICE_PORT < 65536
            assert cls.MAX_PROCESSING_TIME > 0
            assert cls.MAX_DATA_SIZE > 0
            assert cls.MAX_CONCURRENT_REQUESTS > 0
            
            return True
        except Exception as e:
            print(f"Erro na validação de configuração: {e}")
            return False
