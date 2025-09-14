"""
Módulo de Observabilidade para GitHub Integration MCP Server v2.0
"""

import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class ObservabilityManager:
    """Gerenciador de observabilidade para GitHub Integration"""
    
    def __init__(self):
        self.metrics = {
            "github_api_calls_total": 0,
            "github_repositories_created_total": 0,
            "github_repositories_accessed_total": 0,
            "github_repositories_listed_total": 0,
            "github_issues_accessed_total": 0,
            "github_prs_accessed_total": 0,
            "github_workflows_accessed_total": 0,
            "github_commits_accessed_total": 0,
            "github_clone_operations_total": 0,
            "github_upload_operations_total": 0,
            "github_errors_total": 0,
            "github_clone_errors_total": 0,
            "github_workflow_errors_total": 0,
            "github_upload_errors_total": 0
        }
        
        self.histograms = {
            "github_clone_duration_seconds": [],
            "github_upload_duration_seconds": [],
            "github_api_response_time_seconds": []
        }
        
        self.gauges = {
            "github_active_uploads": 0,
            "github_repositories_count": 0,
            "github_issues_count": 0,
            "github_prs_count": 0
        }
        
        self.logs = []
    
    def setup_github_metrics(self):
        """Configurar métricas específicas do GitHub"""
        logger.info("🔧 Configurando métricas do GitHub Integration...")
        
        # Métricas de API
        self.metrics.update({
            "github_api_calls_total": 0,
            "github_api_rate_limit_remaining": 5000,
            "github_api_rate_limit_reset": 0
        })
        
        # Métricas de operações
        self.metrics.update({
            "github_repository_operations_total": 0,
            "github_file_operations_total": 0,
            "github_workflow_operations_total": 0
        })
        
        logger.info("✅ Métricas do GitHub configuradas")
    
    def increment_counter(self, metric_name: str, labels: Optional[Dict[str, str]] = None):
        """Incrementar contador"""
        try:
            if metric_name in self.metrics:
                self.metrics[metric_name] += 1
                
                # Log estruturado
                log_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "level": "info",
                    "metric": metric_name,
                    "value": self.metrics[metric_name],
                    "labels": labels or {},
                    "service": "github-integration"
                }
                
                self.logs.append(log_entry)
                logger.info(f"📊 Métrica incrementada: {metric_name} = {self.metrics[metric_name]}")
            else:
                logger.warning(f"⚠️ Métrica não encontrada: {metric_name}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao incrementar métrica {metric_name}: {e}")
    
    def record_histogram(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Registrar valor em histograma"""
        try:
            if metric_name in self.histograms:
                self.histograms[metric_name].append({
                    "value": value,
                    "timestamp": datetime.now().isoformat(),
                    "labels": labels or {}
                })
                
                # Manter apenas os últimos 1000 valores
                if len(self.histograms[metric_name]) > 1000:
                    self.histograms[metric_name] = self.histograms[metric_name][-1000:]
                
                logger.info(f"📈 Histograma registrado: {metric_name} = {value}")
            else:
                logger.warning(f"⚠️ Histograma não encontrado: {metric_name}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao registrar histograma {metric_name}: {e}")
    
    def set_gauge(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Definir valor de gauge"""
        try:
            if metric_name in self.gauges:
                self.gauges[metric_name] = value
                
                logger.info(f"📊 Gauge definido: {metric_name} = {value}")
            else:
                logger.warning(f"⚠️ Gauge não encontrado: {metric_name}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao definir gauge {metric_name}: {e}")
    
    def log_github_operation(self, operation: str, status: str, duration: float, details: Optional[Dict[str, Any]] = None):
        """Log de operação GitHub"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "level": "info" if status == "success" else "error",
                "event": "github_operation",
                "operation": operation,
                "status": status,
                "duration_seconds": duration,
                "service": "github-integration",
                "details": details or {}
            }
            
            self.logs.append(log_entry)
            
            if status == "success":
                logger.info(f"✅ Operação GitHub: {operation} - {duration:.2f}s")
            else:
                logger.error(f"❌ Operação GitHub falhou: {operation} - {duration:.2f}s")
                
        except Exception as e:
            logger.error(f"❌ Erro ao logar operação GitHub: {e}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Obter todas as métricas"""
        try:
            # Calcular estatísticas dos histogramas
            histogram_stats = {}
            for name, values in self.histograms.items():
                if values:
                    histogram_values = [v["value"] for v in values]
                    histogram_stats[name] = {
                        "count": len(histogram_values),
                        "min": min(histogram_values),
                        "max": max(histogram_values),
                        "avg": sum(histogram_values) / len(histogram_values),
                        "latest": histogram_values[-1] if histogram_values else 0
                    }
                else:
                    histogram_stats[name] = {
                        "count": 0,
                        "min": 0,
                        "max": 0,
                        "avg": 0,
                        "latest": 0
                    }
            
            return {
                "counters": self.metrics,
                "histograms": histogram_stats,
                "gauges": self.gauges,
                "logs_count": len(self.logs),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Erro ao obter métricas: {e}")
            return {"error": str(e)}
    
    def get_recent_logs(self, limit: int = 100) -> list:
        """Obter logs recentes"""
        try:
            return self.logs[-limit:] if self.logs else []
        except Exception as e:
            logger.error(f"❌ Erro ao obter logs: {e}")
            return []
    
    def clear_old_logs(self, max_logs: int = 1000):
        """Limpar logs antigos"""
        try:
            if len(self.logs) > max_logs:
                self.logs = self.logs[-max_logs:]
                logger.info(f"🧹 Logs antigos removidos, mantidos {max_logs} logs recentes")
        except Exception as e:
            logger.error(f"❌ Erro ao limpar logs: {e}")
    
    def export_metrics_prometheus(self) -> str:
        """Exportar métricas no formato Prometheus"""
        try:
            prometheus_metrics = []
            
            # Contadores
            for name, value in self.metrics.items():
                prometheus_metrics.append(f"# HELP {name} GitHub Integration metric")
                prometheus_metrics.append(f"# TYPE {name} counter")
                prometheus_metrics.append(f"{name} {value}")
            
            # Gauges
            for name, value in self.gauges.items():
                prometheus_metrics.append(f"# HELP {name} GitHub Integration gauge")
                prometheus_metrics.append(f"# TYPE {name} gauge")
                prometheus_metrics.append(f"{name} {value}")
            
            # Histogramas (simplificado)
            for name, values in self.histograms.items():
                if values:
                    histogram_values = [v["value"] for v in values]
                    prometheus_metrics.append(f"# HELP {name} GitHub Integration histogram")
                    prometheus_metrics.append(f"# TYPE {name} histogram")
                    prometheus_metrics.append(f"{name}_count {len(histogram_values)}")
                    prometheus_metrics.append(f"{name}_sum {sum(histogram_values)}")
                    prometheus_metrics.append(f"{name}_avg {sum(histogram_values) / len(histogram_values)}")
            
            return "\n".join(prometheus_metrics)
            
        except Exception as e:
            logger.error(f"❌ Erro ao exportar métricas Prometheus: {e}")
            return f"# ERROR: {str(e)}"
