"""
Serviço de AgentOps - Observabilidade e Análise de Performance
Versão: 2.0
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
import logging
from contextlib import asynccontextmanager

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Modelos de dados
class TraceData(BaseModel):
    execution_id: str
    agent_id: str
    workflow_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str  # "running", "success", "error"
    steps: List[Dict[str, Any]] = []
    metrics: Dict[str, Any] = {}
    cost_data: Dict[str, Any] = {}

class CostMetrics(BaseModel):
    agent_id: str
    workflow_name: str
    period: str  # "hour", "day", "week", "month"
    total_cost: float
    token_usage: int
    execution_count: int
    avg_cost_per_execution: float

class PerformanceMetrics(BaseModel):
    agent_id: str
    workflow_name: str
    period: str
    avg_execution_time: float
    success_rate: float
    throughput: float  # execuções por hora
    error_rate: float

class AnomalyAlert(BaseModel):
    alert_id: str
    agent_id: str
    alert_type: str  # "performance", "cost", "error_rate"
    severity: str  # "low", "medium", "high", "critical"
    message: str
    timestamp: datetime
    metrics: Dict[str, Any]

# Estado global para simulação (em produção seria banco de dados)
traces_db: Dict[str, TraceData] = {}
cost_metrics_db: List[CostMetrics] = []
performance_metrics_db: List[PerformanceMetrics] = []
anomaly_alerts_db: List[AnomalyAlert] = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciamento do ciclo de vida da aplicação"""
    logger.info("🚀 Iniciando AgentOps Service v2.0")
    
    # Inicializar dados de exemplo
    await initialize_sample_data()
    
    yield
    
    logger.info("🛑 Finalizando AgentOps Service")

app = FastAPI(
    title="AgentOps Service v2.0",
    description="Serviço de observabilidade e análise de performance para agentes de IA",
    version="2.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def initialize_sample_data():
    """Inicializar dados de exemplo para demonstração"""
    logger.info("📊 Inicializando dados de exemplo...")
    
    # Trace de exemplo
    sample_trace = TraceData(
        execution_id="exec_001",
        agent_id="ocean_pdf_agent",
        workflow_name="ocean_pdf_extraction_v2",
        start_time=datetime.now() - timedelta(minutes=5),
        end_time=datetime.now(),
        status="success",
        steps=[
            {"step": "analyze_pdf", "duration": 30, "status": "success"},
            {"step": "execute_extraction", "duration": 120, "status": "success"},
            {"step": "validate_data", "duration": 15, "status": "success"},
            {"step": "finalize_and_calculate_roi", "duration": 10, "status": "success"}
        ],
        metrics={
            "total_duration": 175,
            "tokens_used": 1250,
            "cost_usd": 0.025,
            "success_rate": 1.0
        },
        cost_data={
            "input_tokens": 800,
            "output_tokens": 450,
            "cost_per_token": 0.00002,
            "total_cost": 0.025
        }
    )
    
    traces_db[sample_trace.execution_id] = sample_trace
    
    # Métricas de custo de exemplo
    sample_cost = CostMetrics(
        agent_id="ocean_pdf_agent",
        workflow_name="ocean_pdf_extraction_v2",
        period="day",
        total_cost=12.50,
        token_usage=62500,
        execution_count=500,
        avg_cost_per_execution=0.025
    )
    
    cost_metrics_db.append(sample_cost)
    
    # Métricas de performance de exemplo
    sample_performance = PerformanceMetrics(
        agent_id="ocean_pdf_agent",
        workflow_name="ocean_pdf_extraction_v2",
        period="day",
        avg_execution_time=175.0,
        success_rate=0.98,
        throughput=20.8,  # execuções por hora
        error_rate=0.02
    )
    
    performance_metrics_db.append(sample_performance)
    
    logger.info("✅ Dados de exemplo inicializados")

# Endpoints da API

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "service": "AgentOps Service v2.0",
        "status": "running",
        "version": "2.0.0",
        "features": [
            "Tracing distribuído",
            "Análise de custos",
            "Métricas de performance",
            "Detecção de anomalias"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/traces")
async def create_trace(trace: TraceData):
    """Criar novo trace de execução"""
    traces_db[trace.execution_id] = trace
    logger.info(f"📊 Trace criado: {trace.execution_id}")
    return {"message": "Trace criado com sucesso", "execution_id": trace.execution_id}

@app.get("/traces/{execution_id}")
async def get_trace(execution_id: str):
    """Obter trace específico"""
    if execution_id not in traces_db:
        raise HTTPException(status_code=404, detail="Trace não encontrado")
    
    return traces_db[execution_id]

@app.get("/traces")
async def list_traces(
    agent_id: Optional[str] = None,
    workflow_name: Optional[str] = None,
    limit: int = 100
):
    """Listar traces com filtros"""
    filtered_traces = []
    
    for trace in traces_db.values():
        if agent_id and trace.agent_id != agent_id:
            continue
        if workflow_name and trace.workflow_name != workflow_name:
            continue
        
        filtered_traces.append(trace)
    
    return filtered_traces[:limit]

@app.get("/metrics/costs")
async def get_cost_metrics(
    agent_id: Optional[str] = None,
    period: str = "day",
    limit: int = 100
):
    """Obter métricas de custo"""
    filtered_metrics = []
    
    for metric in cost_metrics_db:
        if agent_id and metric.agent_id != agent_id:
            continue
        if metric.period != period:
            continue
        
        filtered_metrics.append(metric)
    
    return filtered_metrics[:limit]

@app.get("/metrics/performance")
async def get_performance_metrics(
    agent_id: Optional[str] = None,
    period: str = "day",
    limit: int = 100
):
    """Obter métricas de performance"""
    filtered_metrics = []
    
    for metric in performance_metrics_db:
        if agent_id and metric.agent_id != agent_id:
            continue
        if metric.period != period:
            continue
        
        filtered_metrics.append(metric)
    
    return filtered_metrics[:limit]

@app.get("/alerts")
async def get_anomaly_alerts(
    severity: Optional[str] = None,
    limit: int = 50
):
    """Obter alertas de anomalias"""
    filtered_alerts = []
    
    for alert in anomaly_alerts_db:
        if severity and alert.severity != severity:
            continue
        
        filtered_alerts.append(alert)
    
    return filtered_alerts[:limit]

@app.get("/dashboard/summary")
async def get_dashboard_summary():
    """Obter resumo para dashboard"""
    total_traces = len(traces_db)
    successful_traces = len([t for t in traces_db.values() if t.status == "success"])
    success_rate = (successful_traces / total_traces * 100) if total_traces > 0 else 0
    
    total_cost = sum([m.total_cost for m in cost_metrics_db])
    total_executions = sum([m.execution_count for m in cost_metrics_db])
    
    return {
        "total_executions": total_executions,
        "success_rate": round(success_rate, 2),
        "total_cost": round(total_cost, 2),
        "avg_cost_per_execution": round(total_cost / total_executions, 4) if total_executions > 0 else 0,
        "active_agents": len(set([t.agent_id for t in traces_db.values()])),
        "active_workflows": len(set([t.workflow_name for t in traces_db.values()])),
        "alerts_count": len(anomaly_alerts_db)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
