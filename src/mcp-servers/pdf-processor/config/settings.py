"""
Configurações do PDF Processor MCP Server
"""

import os
from typing import Dict, Any

class PDFProcessorConfig:
    """Configurações centralizadas do PDF Processor"""
    
    # Configurações do Serviço
    SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8000"))
    SERVICE_NAME = os.getenv("SERVICE_NAME", "pdf_processor")
    SERVICE_VERSION = os.getenv("SERVICE_VERSION", "2.0.0")
    
    # Configurações de Processamento
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "104857600"))  # 100MB
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "1000000"))  # 1M caracteres
    MAX_CONCURRENT_PROCESSING = int(os.getenv("MAX_CONCURRENT_PROCESSING", "5"))
    MAX_PAGES_DEFAULT = int(os.getenv("MAX_PAGES_DEFAULT", "100"))
    
    # Configurações de Extração
    INCLUDE_IMAGES = os.getenv("INCLUDE_IMAGES", "false").lower() == "true"
    INCLUDE_TABLES = os.getenv("INCLUDE_TABLES", "true").lower() == "true"
    EXTRACT_METADATA = os.getenv("EXTRACT_METADATA", "true").lower() == "true"
    
    # Configurações de Log
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configurações de Observabilidade
    METRICS_PORT = int(os.getenv("METRICS_PORT", "8096"))
    ENABLE_TRACING = os.getenv("ENABLE_TRACING", "true").lower() == "true"
    
    # Configurações de Governança
    ENABLE_GOVERNANCE = os.getenv("ENABLE_GOVERNANCE", "true").lower() == "true"
    AUTO_SNAPSHOT = os.getenv("AUTO_SNAPSHOT", "true").lower() == "true"
    
    # Campos de extração padrão
    DEFAULT_EXTRACTION_FIELDS = [
        "title", "author", "summary", "keywords",
        "data_science_topics", "programming_languages", "tools_frameworks"
    ]
    
    # Palavras-chave para análise de Data Science
    DATA_SCIENCE_KEYWORDS = [
        'machine learning', 'deep learning', 'neural networks', 'ai', 'artificial intelligence',
        'data analysis', 'statistics', 'regression', 'classification', 'clustering',
        'python', 'r', 'sql', 'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch',
        'big data', 'hadoop', 'spark', 'data visualization', 'matplotlib', 'seaborn',
        'data mining', 'predictive modeling', 'feature engineering', 'model evaluation',
        'supervised learning', 'unsupervised learning', 'reinforcement learning',
        'natural language processing', 'nlp', 'computer vision', 'time series',
        'recommendation systems', 'anomaly detection', 'ensemble methods'
    ]
    
    # Linguagens de programação
    PROGRAMMING_LANGUAGES = [
        'python', 'r', 'sql', 'java', 'javascript', 'julia', 'matlab', 'scala',
        'c++', 'c#', 'go', 'rust', 'swift', 'kotlin'
    ]
    
    # Ferramentas e frameworks
    TOOLS_FRAMEWORKS = [
        'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'matplotlib',
        'seaborn', 'jupyter', 'apache spark', 'hadoop', 'kubernetes', 'docker',
        'git', 'aws', 'google cloud', 'azure', 'tableau', 'power bi', 'elasticsearch'
    ]
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Retorna configurações como dicionário"""
        return {
            "service_port": cls.SERVICE_PORT,
            "service_name": cls.SERVICE_NAME,
            "service_version": cls.SERVICE_VERSION,
            "max_file_size": cls.MAX_FILE_SIZE,
            "max_text_length": cls.MAX_TEXT_LENGTH,
            "max_concurrent_processing": cls.MAX_CONCURRENT_PROCESSING,
            "max_pages_default": cls.MAX_PAGES_DEFAULT,
            "include_images": cls.INCLUDE_IMAGES,
            "include_tables": cls.INCLUDE_TABLES,
            "extract_metadata": cls.EXTRACT_METADATA,
            "log_level": cls.LOG_LEVEL,
            "metrics_port": cls.METRICS_PORT,
            "enable_tracing": cls.ENABLE_TRACING,
            "enable_governance": cls.ENABLE_GOVERNANCE,
            "auto_snapshot": cls.AUTO_SNAPSHOT,
            "default_extraction_fields": cls.DEFAULT_EXTRACTION_FIELDS,
            "data_science_keywords_count": len(cls.DATA_SCIENCE_KEYWORDS),
            "programming_languages_count": len(cls.PROGRAMMING_LANGUAGES),
            "tools_frameworks_count": len(cls.TOOLS_FRAMEWORKS)
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida se as configurações estão corretas"""
        try:
            # Verificar se valores numéricos são válidos
            assert cls.SERVICE_PORT > 0 and cls.SERVICE_PORT < 65536
            assert cls.MAX_FILE_SIZE > 0
            assert cls.MAX_TEXT_LENGTH > 0
            assert cls.MAX_CONCURRENT_PROCESSING > 0
            assert cls.MAX_PAGES_DEFAULT > 0
            
            return True
        except Exception as e:
            print(f"Erro na validação de configuração: {e}")
            return False
