"""
Configurações de Observabilidade para PDF Processor
Implementa métricas Prometheus, tracing e logging estruturado
"""

import time
import logging
from functools import wraps
from typing import Dict, Any, Optional
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import json

# Métricas Prometheus
pdf_processing_counter = Counter(
    'pdf_processor_requests_total', 
    'Total number of PDF processing requests',
    ['status', 'extraction_fields_count']
)

pdf_processing_duration = Histogram(
    'pdf_processor_processing_duration_seconds',
    'Time spent processing PDFs',
    ['operation_type']
)

pdf_file_size_histogram = Histogram(
    'pdf_processor_file_size_bytes',
    'Size of processed PDF files',
    ['operation_type']
)

pdf_pages_histogram = Histogram(
    'pdf_processor_pages_processed',
    'Number of pages processed',
    ['operation_type']
)

active_processing_gauge = Gauge(
    'pdf_processor_active_processing',
    'Number of PDFs currently being processed'
)

batch_processing_counter = Counter(
    'pdf_processor_batch_operations_total',
    'Total number of batch processing operations',
    ['status', 'total_files']
)

text_extraction_counter = Counter(
    'pdf_processor_text_extractions_total',
    'Total number of text extractions',
    ['method', 'status']
)

error_counter = Counter(
    'pdf_processor_errors_total',
    'Total number of errors',
    ['error_type', 'operation']
)

class PDFObservabilityManager:
    """Gerenciador de observabilidade para PDF Processor"""
    
    def __init__(self, port: int = 8096):
        self.port = port
        self.logger = self._setup_structured_logging()
        self._start_metrics_server()
    
    def _setup_structured_logging(self) -> logging.Logger:
        """Configura logging estruturado em JSON"""
        logger = logging.getLogger('pdf_processor')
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
                "service": "pdf_processor",
                "message": "Prometheus metrics server started"
            }))
        except Exception as e:
            self.logger.error(json.dumps({
                "event": "metrics_server_error",
                "error": str(e),
                "service": "pdf_processor",
                "message": "Failed to start metrics server"
            }))
    
    def log_structured(self, level: str, event: str, **kwargs):
        """Log estruturado em formato JSON"""
        log_data = {
            "timestamp": time.time(),
            "level": level,
            "event": event,
            "service": "pdf_processor",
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
    
    def track_pdf_processing(self, status: str, duration: float, pages: int, file_size: int):
        """Track métricas de processamento de PDF"""
        pdf_processing_counter.labels(status=status, extraction_fields_count="multiple").inc()
        pdf_processing_duration.labels(operation_type="single_pdf").observe(duration)
        pdf_file_size_histogram.labels(operation_type="single_pdf").observe(file_size)
        pdf_pages_histogram.labels(operation_type="single_pdf").observe(pages)
        
        self.log_structured("info", "pdf_processing_completed", 
                          status=status, duration=duration, 
                          pages=pages, file_size=file_size)
    
    def track_batch_processing(self, status: str, duration: float, total_files: int, 
                             successful_files: int, failed_files: int):
        """Track métricas de processamento em lote"""
        batch_processing_counter.labels(status=status, total_files=str(total_files)).inc()
        pdf_processing_duration.labels(operation_type="batch_processing").observe(duration)
        
        self.log_structured("info", "batch_processing_completed",
                          status=status, duration=duration, total_files=total_files,
                          successful_files=successful_files, failed_files=failed_files)
    
    def track_text_extraction(self, method: str, status: str, pages_processed: int):
        """Track métricas de extração de texto"""
        text_extraction_counter.labels(method=method, status=status).inc()
        
        self.log_structured("info", "text_extraction_completed",
                          method=method, status=status, pages_processed=pages_processed)
    
    def track_error(self, error_type: str, operation: str, error_message: str):
        """Track erros"""
        error_counter.labels(error_type=error_type, operation=operation).inc()
        
        self.log_structured("error", "error_occurred",
                          error_type=error_type, operation=operation,
                          error_message=error_message)
    
    def update_active_processing(self, count: int):
        """Atualiza contador de processamentos ativos"""
        active_processing_gauge.set(count)
    
    def track_field_extraction(self, field: str, success: bool, extraction_time: float):
        """Track extração de campos específicos"""
        self.log_structured("debug", "field_extraction_completed",
                          field=field, success=success, extraction_time=extraction_time)

# Decorator para tracing automático
def trace_pdf_operation(operation_name: str, observability: PDFObservabilityManager):
    """Decorator para tracing automático de operações de PDF"""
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

def trace_sync_pdf_operation(operation_name: str, observability: PDFObservabilityManager):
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
observability = PDFObservabilityManager()
