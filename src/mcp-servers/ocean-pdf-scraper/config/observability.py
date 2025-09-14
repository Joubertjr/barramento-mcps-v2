"""
Configurações de Observabilidade para Ocean PDF Scraper
Implementa métricas Prometheus, tracing e logging estruturado
"""

import time
import logging
from functools import wraps
from typing import Dict, Any, Optional
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import json

# Métricas Prometheus
download_counter = Counter(
    'ocean_pdf_downloads_total', 
    'Total number of PDF downloads',
    ['status', 'keyword']
)

download_size_histogram = Histogram(
    'ocean_pdf_download_size_bytes',
    'Size of downloaded PDFs in bytes',
    ['keyword']
)

download_duration_histogram = Histogram(
    'ocean_pdf_download_duration_seconds',
    'Time spent downloading PDFs',
    ['keyword']
)

verification_counter = Counter(
    'ocean_pdf_verifications_total',
    'Total number of file verifications',
    ['status']
)

active_downloads_gauge = Gauge(
    'ocean_pdf_active_downloads',
    'Number of active downloads'
)

workflow_duration_histogram = Histogram(
    'ocean_pdf_workflow_duration_seconds',
    'Total workflow execution time',
    ['keyword', 'max_downloads']
)

error_counter = Counter(
    'ocean_pdf_errors_total',
    'Total number of errors',
    ['error_type', 'operation']
)

class ObservabilityManager:
    """Gerenciador de observabilidade para Ocean PDF Scraper"""
    
    def __init__(self, port: int = 8095):
        self.port = port
        self.logger = self._setup_structured_logging()
        self._start_metrics_server()
    
    def _setup_structured_logging(self) -> logging.Logger:
        """Configura logging estruturado em JSON"""
        logger = logging.getLogger('ocean_pdf_scraper')
        logger.setLevel(logging.INFO)
        
        # Handler para logs estruturados
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _start_metrics_server(self):
        """Inicia servidor de métricas Prometheus"""
        try:
            start_http_server(self.port)
            self.logger.info(json.dumps({
                "event": "metrics_server_started",
                "port": self.port,
                "message": "Prometheus metrics server started"
            }))
        except Exception as e:
            self.logger.error(json.dumps({
                "event": "metrics_server_error",
                "error": str(e),
                "message": "Failed to start metrics server"
            }))
    
    def log_structured(self, level: str, event: str, **kwargs):
        """Log estruturado em formato JSON"""
        log_data = {
            "timestamp": time.time(),
            "level": level,
            "event": event,
            "service": "ocean_pdf_scraper",
            **kwargs
        }
        
        if level == "info":
            self.logger.info(json.dumps(log_data))
        elif level == "error":
            self.logger.error(json.dumps(log_data))
        elif level == "warning":
            self.logger.warning(json.dumps(log_data))
        elif level == "debug":
            self.logger.debug(json.dumps(log_data))
    
    def track_download(self, keyword: str, status: str, size_bytes: int, duration: float):
        """Track métricas de download"""
        download_counter.labels(status=status, keyword=keyword).inc()
        download_size_histogram.labels(keyword=keyword).observe(size_bytes)
        download_duration_histogram.labels(keyword=keyword).observe(duration)
        
        self.log_structured("info", "download_completed", 
                          keyword=keyword, status=status, 
                          size_bytes=size_bytes, duration=duration)
    
    def track_verification(self, status: str, files_count: int, total_size_mb: float):
        """Track métricas de verificação"""
        verification_counter.labels(status=status).inc()
        
        self.log_structured("info", "verification_completed",
                          status=status, files_count=files_count,
                          total_size_mb=total_size_mb)
    
    def track_workflow(self, keyword: str, max_downloads: int, duration: float, 
                      successful_downloads: int, total_results: Optional[int] = None):
        """Track métricas de workflow completo"""
        workflow_duration_histogram.labels(
            keyword=keyword, max_downloads=str(max_downloads)
        ).observe(duration)
        
        self.log_structured("info", "workflow_completed",
                          keyword=keyword, max_downloads=max_downloads,
                          duration=duration, successful_downloads=successful_downloads,
                          total_results=total_results)
    
    def track_error(self, error_type: str, operation: str, error_message: str):
        """Track erros"""
        error_counter.labels(error_type=error_type, operation=operation).inc()
        
        self.log_structured("error", "error_occurred",
                          error_type=error_type, operation=operation,
                          error_message=error_message)
    
    def update_active_downloads(self, count: int):
        """Atualiza contador de downloads ativos"""
        active_downloads_gauge.set(count)

# Decorator para tracing automático
def trace_operation(operation_name: str, observability: ObservabilityManager):
    """Decorator para tracing automático de operações"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                observability.log_structured("info", f"{operation_name}_started")
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                observability.log_structured("info", f"{operation_name}_completed", 
                                           duration=duration)
                return result
            except Exception as e:
                duration = time.time() - start_time
                observability.track_error("exception", operation_name, str(e))
                raise
        return async_wrapper
    return decorator

def trace_sync_operation(operation_name: str, observability: ObservabilityManager):
    """Decorator para tracing automático de operações síncronas"""
    def decorator(func):
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                observability.log_structured("info", f"{operation_name}_started")
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                observability.log_structured("info", f"{operation_name}_completed", 
                                           duration=duration)
                return result
            except Exception as e:
                duration = time.time() - start_time
                observability.track_error("exception", operation_name, str(e))
                raise
        return sync_wrapper
    return decorator

# Instância global de observabilidade
observability = ObservabilityManager()
