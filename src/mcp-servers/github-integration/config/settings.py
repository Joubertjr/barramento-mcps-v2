"""
Configurações do GitHub Integration MCP Server v2.0
"""

import os
from typing import Optional
from pydantic import BaseSettings

class Settings(BaseSettings):
    """Configurações do GitHub Integration Service"""
    
    # Configurações básicas
    service_name: str = "github-integration"
    version: str = "2.0.0"
    port: int = 8009
    host: str = "0.0.0.0"
    
    # Configurações GitHub
    github_token: Optional[str] = os.getenv("GITHUB_TOKEN")
    github_username: Optional[str] = os.getenv("GITHUB_USERNAME")
    github_base_url: str = "https://api.github.com"
    
    # Configurações de upload
    max_upload_size_mb: int = 100
    upload_timeout_seconds: int = 300
    max_concurrent_uploads: int = 3
    
    # Configurações de cache
    cache_ttl_seconds: int = 3600
    max_cache_size_mb: int = 500
    
    # Configurações de observabilidade
    enable_metrics: bool = True
    enable_tracing: bool = True
    log_level: str = "INFO"
    
    # Configurações de governança
    enable_governance: bool = True
    governance_policies: list = [
        "security_scan",
        "code_quality",
        "dependency_check",
        "license_compliance"
    ]
    
    # Configurações de deployment
    auto_deploy_enabled: bool = True
    deployment_strategies: list = ["docker", "kubernetes", "serverless"]
    default_deployment_strategy: str = "docker"
    
    # Configurações de segurança
    enable_security_scan: bool = True
    allowed_file_types: list = [
        ".py", ".md", ".txt", ".yml", ".yaml", ".json", 
        ".dockerfile", ".gitignore", ".env.example"
    ]
    blocked_file_types: list = [
        ".env", ".key", ".pem", ".p12", ".pfx", ".jks"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Instância global das configurações
settings = Settings()
