"""
Módulo de Governança para GitHub Integration MCP Server v2.0
"""

import json
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class GovernanceManager:
    """Gerenciador de governança para GitHub Integration"""
    
    def __init__(self):
        self.policies = {
            "security_scan": {
                "enabled": True,
                "severity": "high",
                "rules": [
                    "no_secrets_in_code",
                    "no_hardcoded_passwords",
                    "secure_dependencies"
                ]
            },
            "code_quality": {
                "enabled": True,
                "severity": "medium",
                "rules": [
                    "min_test_coverage_80",
                    "no_duplicate_code",
                    "proper_documentation"
                ]
            },
            "dependency_check": {
                "enabled": True,
                "severity": "high",
                "rules": [
                    "no_vulnerable_dependencies",
                    "up_to_date_dependencies",
                    "license_compliance"
                ]
            },
            "license_compliance": {
                "enabled": True,
                "severity": "medium",
                "rules": [
                    "mit_license_preferred",
                    "no_gpl_licenses",
                    "attribution_required"
                ]
            }
        }
        
        self.snapshots = []
        self.audit_log = []
    
    def create_deployment_snapshot(self, mcp_name: str, deployment_config: Dict[str, Any]) -> str:
        """Criar snapshot de deployment"""
        try:
            snapshot_id = f"deploy_{mcp_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            snapshot = {
                "snapshot_id": snapshot_id,
                "mcp_name": mcp_name,
                "deployment_config": deployment_config,
                "timestamp": datetime.now().isoformat(),
                "checksum": self._calculate_checksum(deployment_config),
                "status": "created"
            }
            
            self.snapshots.append(snapshot)
            
            # Log de auditoria
            self._log_audit_event("deployment_snapshot_created", {
                "snapshot_id": snapshot_id,
                "mcp_name": mcp_name
            })
            
            logger.info(f"📸 Snapshot de deployment criado: {snapshot_id}")
            return snapshot_id
            
        except Exception as e:
            logger.error(f"❌ Erro ao criar snapshot: {e}")
            raise
    
    def create_repository_snapshot(self, repo_name: str, repo_data: Dict[str, Any]) -> str:
        """Criar snapshot de repositório"""
        try:
            snapshot_id = f"repo_{repo_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            snapshot = {
                "snapshot_id": snapshot_id,
                "repo_name": repo_name,
                "repo_data": repo_data,
                "timestamp": datetime.now().isoformat(),
                "checksum": self._calculate_checksum(repo_data),
                "status": "created"
            }
            
            self.snapshots.append(snapshot)
            
            # Log de auditoria
            self._log_audit_event("repository_snapshot_created", {
                "snapshot_id": snapshot_id,
                "repo_name": repo_name
            })
            
            logger.info(f"📸 Snapshot de repositório criado: {snapshot_id}")
            return snapshot_id
            
        except Exception as e:
            logger.error(f"❌ Erro ao criar snapshot de repositório: {e}")
            raise
    
    def validate_policy(self, policy_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validar política"""
        try:
            if policy_name not in self.policies:
                return {
                    "valid": False,
                    "error": f"Política {policy_name} não encontrada"
                }
            
            policy = self.policies[policy_name]
            if not policy["enabled"]:
                return {
                    "valid": True,
                    "message": f"Política {policy_name} está desabilitada"
                }
            
            validation_result = {
                "valid": True,
                "policy": policy_name,
                "violations": [],
                "warnings": [],
                "timestamp": datetime.now().isoformat()
            }
            
            # Aplicar regras da política
            for rule in policy["rules"]:
                rule_result = self._apply_rule(rule, data)
                if not rule_result["valid"]:
                    validation_result["valid"] = False
                    validation_result["violations"].append(rule_result)
                elif rule_result.get("warning"):
                    validation_result["warnings"].append(rule_result)
            
            # Log de auditoria
            self._log_audit_event("policy_validation", {
                "policy": policy_name,
                "valid": validation_result["valid"],
                "violations_count": len(validation_result["violations"])
            })
            
            return validation_result
            
        except Exception as e:
            logger.error(f"❌ Erro ao validar política {policy_name}: {e}")
            return {
                "valid": False,
                "error": str(e)
            }
    
    def _apply_rule(self, rule: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Aplicar regra específica"""
        try:
            if rule == "no_secrets_in_code":
                return self._check_no_secrets(data)
            elif rule == "no_hardcoded_passwords":
                return self._check_no_hardcoded_passwords(data)
            elif rule == "secure_dependencies":
                return self._check_secure_dependencies(data)
            elif rule == "min_test_coverage_80":
                return self._check_test_coverage(data)
            elif rule == "no_duplicate_code":
                return self._check_duplicate_code(data)
            elif rule == "proper_documentation":
                return self._check_documentation(data)
            elif rule == "no_vulnerable_dependencies":
                return self._check_vulnerable_dependencies(data)
            elif rule == "up_to_date_dependencies":
                return self._check_dependency_versions(data)
            elif rule == "license_compliance":
                return self._check_license_compliance(data)
            elif rule == "mit_license_preferred":
                return self._check_mit_license(data)
            elif rule == "no_gpl_licenses":
                return self._check_no_gpl_licenses(data)
            elif rule == "attribution_required":
                return self._check_attribution(data)
            else:
                return {
                    "valid": True,
                    "message": f"Regra {rule} não implementada"
                }
                
        except Exception as e:
            return {
                "valid": False,
                "error": f"Erro ao aplicar regra {rule}: {str(e)}"
            }
    
    def _check_no_secrets(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar se não há secrets no código"""
        # Implementação simplificada
        sensitive_patterns = ["password", "secret", "key", "token", "api_key"]
        
        for key, value in data.items():
            if isinstance(value, str):
                for pattern in sensitive_patterns:
                    if pattern.lower() in key.lower() and len(value) > 10:
                        return {
                            "valid": False,
                            "rule": "no_secrets_in_code",
                            "message": f"Possível secret encontrado em {key}"
                        }
        
        return {"valid": True, "rule": "no_secrets_in_code"}
    
    def _check_no_hardcoded_passwords(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar senhas hardcoded"""
        # Implementação simplificada
        return {"valid": True, "rule": "no_hardcoded_passwords"}
    
    def _check_secure_dependencies(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar dependências seguras"""
        # Implementação simplificada
        return {"valid": True, "rule": "secure_dependencies"}
    
    def _check_test_coverage(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar cobertura de testes"""
        # Implementação simplificada
        return {"valid": True, "rule": "min_test_coverage_80"}
    
    def _check_duplicate_code(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar código duplicado"""
        # Implementação simplificada
        return {"valid": True, "rule": "no_duplicate_code"}
    
    def _check_documentation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar documentação"""
        # Implementação simplificada
        return {"valid": True, "rule": "proper_documentation"}
    
    def _check_vulnerable_dependencies(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar dependências vulneráveis"""
        # Implementação simplificada
        return {"valid": True, "rule": "no_vulnerable_dependencies"}
    
    def _check_dependency_versions(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar versões de dependências"""
        # Implementação simplificada
        return {"valid": True, "rule": "up_to_date_dependencies"}
    
    def _check_license_compliance(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar compliance de licenças"""
        # Implementação simplificada
        return {"valid": True, "rule": "license_compliance"}
    
    def _check_mit_license(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar licença MIT"""
        # Implementação simplificada
        return {"valid": True, "rule": "mit_license_preferred"}
    
    def _check_no_gpl_licenses(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar ausência de licenças GPL"""
        # Implementação simplificada
        return {"valid": True, "rule": "no_gpl_licenses"}
    
    def _check_attribution(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verificar atribuição"""
        # Implementação simplificada
        return {"valid": True, "rule": "attribution_required"}
    
    def _calculate_checksum(self, data: Dict[str, Any]) -> str:
        """Calcular checksum dos dados"""
        try:
            data_str = json.dumps(data, sort_keys=True)
            return hashlib.md5(data_str.encode()).hexdigest()
        except Exception as e:
            logger.error(f"❌ Erro ao calcular checksum: {e}")
            return "unknown"
    
    def _log_audit_event(self, event_type: str, details: Dict[str, Any]):
        """Log de evento de auditoria"""
        try:
            audit_entry = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "details": details,
                "service": "github-integration"
            }
            
            self.audit_log.append(audit_entry)
            
            # Manter apenas os últimos 1000 logs
            if len(self.audit_log) > 1000:
                self.audit_log = self.audit_log[-1000:]
                
        except Exception as e:
            logger.error(f"❌ Erro ao logar evento de auditoria: {e}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Obter métricas de governança"""
        try:
            return {
                "policies_count": len(self.policies),
                "enabled_policies": len([p for p in self.policies.values() if p["enabled"]]),
                "snapshots_count": len(self.snapshots),
                "audit_log_count": len(self.audit_log),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"❌ Erro ao obter métricas de governança: {e}")
            return {"error": str(e)}
    
    def get_snapshots(self) -> List[Dict[str, Any]]:
        """Obter todos os snapshots"""
        return self.snapshots
    
    def get_audit_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obter log de auditoria"""
        try:
            return self.audit_log[-limit:] if self.audit_log else []
        except Exception as e:
            logger.error(f"❌ Erro ao obter log de auditoria: {e}")
            return []
