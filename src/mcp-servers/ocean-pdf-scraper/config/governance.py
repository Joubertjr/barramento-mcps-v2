"""
Sistema de Governança GitOps para Ocean PDF Scraper
Implementa versionamento, snapshots e políticas de compliance
"""

import json
import hashlib
import git
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from pathlib import Path
import yaml

class GovernanceManager:
    """Gerenciador de governança GitOps para MCPs"""
    
    def __init__(self, repo_path: str = ".", config_path: str = "config/"):
        self.repo_path = Path(repo_path)
        self.config_path = Path(config_path)
        self.governance_config = self._load_governance_config()
        
    def _load_governance_config(self) -> Dict[str, Any]:
        """Carrega configurações de governança"""
        default_config = {
            "versioning": {
                "scheme": "semantic",
                "auto_increment_patch": True,
                "require_approval_minor": True,
                "require_approval_major": True
            },
            "compliance": {
                "max_file_size_mb": 100,
                "allowed_file_types": [".pdf", ".txt", ".json", ".yaml"],
                "scan_for_secrets": True,
                "require_tests": True
            },
            "deployment": {
                "environments": ["dev", "staging", "prod"],
                "auto_deploy_dev": True,
                "auto_deploy_staging": False,
                "auto_deploy_prod": False,
                "approval_required": ["staging", "prod"]
            },
            "retention": {
                "snapshot_retention_days": 365,
                "log_retention_days": 90,
                "artifact_retention_days": 180
            }
        }
        
        config_file = self.config_path / "governance.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def create_mcp_snapshot(self, mcp_config: Dict[str, Any]) -> str:
        """Cria snapshot imutável de configuração do MCP"""
        snapshot_id = self._generate_snapshot_id()
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Congela todas as dependências
        frozen_config = {
            "snapshot_id": snapshot_id,
            "created_at": timestamp,
            "mcp_name": "ocean-pdf-scraper",
            "version": mcp_config.get("version", "1.0.0"),
            "configuration": mcp_config,
            "dependencies": self._freeze_dependencies(),
            "environment": self._capture_environment(),
            "compliance_check": self._run_compliance_check(mcp_config),
            "retention_policy": self.governance_config["retention"]
        }
        
        # Salva snapshot
        snapshot_path = self.config_path / "snapshots" / f"{snapshot_id}.json"
        snapshot_path.parent.mkdir(exist_ok=True)
        
        with open(snapshot_path, 'w') as f:
            json.dump(frozen_config, f, indent=2)
        
        # Commit no Git se disponível
        self._commit_snapshot(snapshot_id, frozen_config)
        
        return snapshot_id
    
    def _generate_snapshot_id(self) -> str:
        """Gera ID único para snapshot"""
        timestamp = datetime.now(timezone.utc).isoformat()
        random_data = f"{timestamp}{id(self)}"
        return hashlib.sha256(random_data.encode()).hexdigest()[:16]
    
    def _freeze_dependencies(self) -> Dict[str, str]:
        """Congela versões de dependências"""
        requirements_file = self.repo_path / "requirements.txt"
        dependencies = {}
        
        if requirements_file.exists():
            with open(requirements_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '==' in line:
                            package, version = line.split('==')
                            dependencies[package.strip()] = version.strip()
                        else:
                            dependencies[line] = "latest"
        
        return dependencies
    
    def _capture_environment(self) -> Dict[str, str]:
        """Captura estado do ambiente"""
        import os
        import sys
        import platform
        
        return {
            "python_version": sys.version,
            "platform": platform.platform(),
            "architecture": platform.architecture()[0],
            "environment_variables": {
                k: v for k, v in os.environ.items() 
                if not any(secret in k.lower() for secret in ['password', 'secret', 'key', 'token'])
            }
        }
    
    def _run_compliance_check(self, mcp_config: Dict[str, Any]) -> Dict[str, Any]:
        """Executa verificações de compliance"""
        compliance_result = {
            "passed": True,
            "checks": [],
            "violations": []
        }
        
        # Verificar tamanho de arquivos
        max_size = self.governance_config["compliance"]["max_file_size_mb"] * 1024 * 1024
        download_dir = Path("/app/_download/verificados")
        
        if download_dir.exists():
            for file_path in download_dir.glob("*.pdf"):
                file_size = file_path.stat().st_size
                if file_size > max_size:
                    compliance_result["passed"] = False
                    compliance_result["violations"].append({
                        "type": "file_size_exceeded",
                        "file": str(file_path),
                        "size_mb": file_size / (1024 * 1024),
                        "max_size_mb": max_size / (1024 * 1024)
                    })
        
        # Verificar tipos de arquivo permitidos
        allowed_types = self.governance_config["compliance"]["allowed_file_types"]
        if download_dir.exists():
            for file_path in download_dir.iterdir():
                if file_path.is_file() and file_path.suffix not in allowed_types:
                    compliance_result["passed"] = False
                    compliance_result["violations"].append({
                        "type": "file_type_not_allowed",
                        "file": str(file_path),
                        "extension": file_path.suffix
                    })
        
        compliance_result["checks"].append({
            "name": "file_size_check",
            "passed": len([v for v in compliance_result["violations"] if v["type"] == "file_size_exceeded"]) == 0
        })
        
        compliance_result["checks"].append({
            "name": "file_type_check", 
            "passed": len([v for v in compliance_result["violations"] if v["type"] == "file_type_not_allowed"]) == 0
        })
        
        return compliance_result
    
    def _commit_snapshot(self, snapshot_id: str, config: Dict[str, Any]):
        """Commit snapshot no Git"""
        try:
            repo = git.Repo(self.repo_path)
            
            # Adiciona arquivo de snapshot
            snapshot_file = self.config_path / "snapshots" / f"{snapshot_id}.json"
            repo.index.add([str(snapshot_file)])
            
            # Commit
            commit_message = f"chore: create MCP snapshot {snapshot_id}\n\n" \
                           f"MCP: ocean-pdf-scraper\n" \
                           f"Version: {config['version']}\n" \
                           f"Compliance: {'PASSED' if config['compliance_check']['passed'] else 'FAILED'}"
            
            repo.index.commit(commit_message)
            
        except Exception as e:
            # Log erro mas não falha o processo
            print(f"Warning: Could not commit snapshot to Git: {e}")
    
    def rollback_to_snapshot(self, snapshot_id: str) -> bool:
        """Rollback para snapshot anterior"""
        snapshot_path = self.config_path / "snapshots" / f"{snapshot_id}.json"
        
        if not snapshot_path.exists():
            return False
        
        with open(snapshot_path, 'r') as f:
            snapshot = json.load(f)
        
        # Restaura configuração
        self._restore_configuration(snapshot)
        
        return True
    
    def _restore_configuration(self, snapshot: Dict[str, Any]):
        """Restaura configuração do snapshot"""
        # Implementar restauração específica
        print(f"Restoring configuration from snapshot {snapshot['snapshot_id']}")
        print(f"Version: {snapshot['version']}")
        print(f"Compliance: {snapshot['compliance_check']['passed']}")
    
    def get_snapshot_history(self) -> List[Dict[str, Any]]:
        """Retorna histórico de snapshots"""
        snapshots_dir = self.config_path / "snapshots"
        history = []
        
        if snapshots_dir.exists():
            for snapshot_file in snapshots_dir.glob("*.json"):
                with open(snapshot_file, 'r') as f:
                    snapshot = json.load(f)
                    history.append({
                        "snapshot_id": snapshot["snapshot_id"],
                        "created_at": snapshot["created_at"],
                        "version": snapshot["version"],
                        "compliance_passed": snapshot["compliance_check"]["passed"]
                    })
        
        return sorted(history, key=lambda x: x["created_at"], reverse=True)
    
    def validate_deployment(self, environment: str) -> Dict[str, Any]:
        """Valida se deployment é permitido para ambiente"""
        validation_result = {
            "allowed": False,
            "reason": "",
            "approval_required": False
        }
        
        if environment not in self.governance_config["deployment"]["environments"]:
            validation_result["reason"] = f"Environment {environment} not configured"
            return validation_result
        
        approval_required = environment in self.governance_config["deployment"]["approval_required"]
        
        if approval_required:
            validation_result["approval_required"] = True
            validation_result["reason"] = f"Approval required for {environment}"
            return validation_result
        
        validation_result["allowed"] = True
        validation_result["reason"] = "Deployment allowed"
        
        return validation_result

# Instância global de governança
governance = GovernanceManager()
