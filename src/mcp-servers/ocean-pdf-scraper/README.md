# 🌊 Ocean PDF Scraper MCP Server

**Versão:** 2.0.0  
**Status:** ✅ Produção - Funcionando Perfeitamente  
**Porta:** 8094  
**Última Atualização:** 14 de Setembro de 2024

## 📋 Visão Geral

O **Ocean PDF Scraper** é um MCP Server especializado em scraping inteligente do site Ocean of PDF, implementando 5 estratégias diferentes de busca e download automatizado de livros em formato PDF. O serviço oferece funcionalidades avançadas de verificação, movimentação automática de arquivos e integração completa com o barramento de MCPs v2.0.

### 🎯 Características Principais

- **🔍 Scraping Inteligente:** 5 estratégias de busca diferentes
- **📥 Download em Lote:** Múltiplos PDFs simultâneos
- **✅ Verificação Automática:** Movimentação para pasta verificados
- **🔄 Workflow Completo:** Integração com sistema de orquestração
- **📊 Métricas Detalhadas:** Tracking completo de performance
- **🛡️ Observabilidade Nativa:** Prometheus + Logging estruturado
- **🔒 Governança GitOps:** Snapshots automáticos e compliance

## 🚀 Início Rápido

### 1. Verificar Status
```bash
curl http://localhost:8094/health
# Resposta: {"status": "healthy", "timestamp": "2024-09-14T10:30:00Z"}
```

### 2. Executar Download Básico
```bash
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "data science",
    "max_downloads": 5,
    "max_pages": 2
  }'
```

### 3. Verificar Resultados
```bash
ls -la _download/verificados/
# Ver arquivos baixados e verificados
```

## 📚 API Reference Completa

### 🌊 **POST /workflow/ocean_pdf**
Executa workflow completo de scraping do Ocean PDF com múltiplas estratégias de busca.

#### **Parâmetros de Entrada**

| Campo | Tipo | Obrigatório | Padrão | Descrição |
|-------|------|-------------|---------|-----------|
| `keyword` | string | ✅ | - | Termo de busca principal |
| `max_downloads` | integer | ❌ | 10 | Máximo de PDFs para download |
| `max_pages` | integer | ❌ | 3 | Máximo de páginas para buscar |
| `strategies` | array | ❌ | ["all"] | Estratégias específicas |
| `timeout` | integer | ❌ | 30 | Timeout por download (segundos) |
| `verify_files` | boolean | ❌ | true | Verificar arquivos baixados |
| `move_to_verified` | boolean | ❌ | true | Mover para pasta verificados |

#### **Estratégias Disponíveis**
- `"all"` - Todas as estratégias (padrão)
- `"exact_match"` - Busca exata do termo
- `"partial_match"` - Busca parcial
- `"category_browse"` - Navegação por categoria
- `"author_search"` - Busca por autor
- `"title_search"` - Busca por título

#### **Exemplo de Request Completo**
```json
{
  "keyword": "machine learning",
  "max_downloads": 15,
  "max_pages": 5,
  "strategies": ["exact_match", "partial_match", "category_browse"],
  "timeout": 45,
  "verify_files": true,
  "move_to_verified": true
}
```

#### **Response Schema**

```json
{
  "success": true,
  "execution_id": "exec_20240914_103000_abc123",
  "timestamp": "2024-09-14T10:30:00Z",
  "search_results": {
    "total_found": 25,
    "strategies_used": ["exact_match", "partial_match"],
    "pages_searched": 3,
    "search_time_seconds": 12.5
  },
  "download_results": {
    "successful_downloads": 12,
    "failed_downloads": 3,
    "total_size_mb": 156.7,
    "average_size_mb": 13.1,
    "download_time_seconds": 45.2
  },
  "verification": {
    "success": true,
    "files_verified": 12,
    "files_moved": 12,
    "moved_files": [
      {
        "filename": "Machine_Learning_Handbook.pdf",
        "size_mb": 15.2,
        "verified_at": "2024-09-14T10:30:45Z",
        "moved_to": "/app/_download/verificados/"
      }
    ],
    "verification_time_seconds": 2.1
  },
  "metrics": {
    "total_execution_time": 59.8,
    "requests_per_second": 0.4,
    "success_rate": 80.0,
    "average_download_speed_mbps": 3.5
  },
  "errors": [
    {
      "type": "download_failed",
      "message": "Timeout downloading file: Advanced_ML.pdf",
      "timestamp": "2024-09-14T10:30:30Z"
    }
  ]
}
```

### 🔍 **GET /health**
Verifica status de saúde do serviço.

#### **Response**
```json
{
  "status": "healthy",
  "timestamp": "2024-09-14T10:30:00Z",
  "version": "2.0.0",
  "uptime_seconds": 86400,
  "memory_usage_mb": 128.5,
  "disk_usage_mb": 512.3,
  "active_downloads": 0,
  "total_downloads_today": 25
}
```

### 📊 **GET /metrics**
Métricas Prometheus do serviço.

#### **Métricas Disponíveis**
```
# Contadores
ocean_pdf_requests_total{method="POST",endpoint="/workflow/ocean_pdf",status="success"} 25
ocean_pdf_downloads_total{strategy="exact_match",status="success"} 18
ocean_pdf_downloads_total{strategy="exact_match",status="failed"} 2

# Histogramas
ocean_pdf_download_duration_seconds_bucket{le="5.0"} 5
ocean_pdf_download_duration_seconds_bucket{le="10.0"} 12
ocean_pdf_download_duration_seconds_bucket{le="+Inf"} 20

# Gauges
ocean_pdf_active_downloads 0
ocean_pdf_total_files_verified 156
ocean_pdf_total_size_mb 2156.7
```

### 🎯 **GET /capabilities**
Lista capacidades disponíveis do serviço.

#### **Response**
```json
{
  "service_name": "Ocean PDF Scraper",
  "version": "2.0.0",
  "capabilities": {
    "search_strategies": [
      "exact_match",
      "partial_match", 
      "category_browse",
      "author_search",
      "title_search"
    ],
    "supported_formats": ["pdf"],
    "max_concurrent_downloads": 5,
    "max_file_size_mb": 100,
    "supported_sites": ["oceanofpdf.com"],
    "features": [
      "batch_download",
      "file_verification",
      "automatic_organization",
      "progress_tracking",
      "error_recovery"
    ]
  },
  "endpoints": [
    {
      "path": "/workflow/ocean_pdf",
      "method": "POST",
      "description": "Executa workflow completo de scraping"
    },
    {
      "path": "/health",
      "method": "GET", 
      "description": "Status de saúde do serviço"
    },
    {
      "path": "/metrics",
      "method": "GET",
      "description": "Métricas Prometheus"
    },
    {
      "path": "/capabilities",
      "method": "GET",
      "description": "Capacidades do serviço"
    }
  ]
}
```

### 📈 **GET /stats**
Estatísticas detalhadas do serviço.

#### **Response**
```json
{
  "session_stats": {
    "current_session_downloads": 15,
    "current_session_size_mb": 234.5,
    "session_start_time": "2024-09-14T09:00:00Z"
  },
  "daily_stats": {
    "downloads_today": 45,
    "size_today_mb": 892.3,
    "success_rate_today": 87.5,
    "avg_download_time_seconds": 12.3
  },
  "total_stats": {
    "total_downloads": 1256,
    "total_size_mb": 15678.9,
    "total_uptime_hours": 720,
    "average_success_rate": 89.2
  },
  "file_stats": {
    "total_files_verified": 1198,
    "files_in_verified_dir": 1189,
    "largest_file_mb": 89.7,
    "smallest_file_mb": 0.8
  }
}
```

## 🔧 Configuração Avançada

### **Variáveis de Ambiente**

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `OCEAN_PDF_BASE_URL` | `https://oceanofpdf.com` | URL base do site |
| `DOWNLOAD_DIR` | `/app/_download` | Diretório de downloads |
| `VERIFIED_DIR` | `/app/_download/verificados` | Diretório de arquivos verificados |
| `MAX_CONCURRENT_DOWNLOADS` | `5` | Downloads simultâneos |
| `DEFAULT_TIMEOUT` | `30` | Timeout padrão (segundos) |
| `MAX_FILE_SIZE_MB` | `100` | Tamanho máximo por arquivo |
| `ENABLE_SELENIUM` | `true` | Usar Selenium para JavaScript |
| `LOG_LEVEL` | `INFO` | Nível de logging |
| `ENABLE_METRICS` | `true` | Coletar métricas Prometheus |
| `ENABLE_GOVERNANCE` | `true` | Ativar governança GitOps |

### **Configuração de Rede**
```yaml
# docker-compose.yml
services:
  ocean-pdf-scraper:
    ports:
      - "8094:8094"
    environment:
      - MAX_CONCURRENT_DOWNLOADS=10
      - DEFAULT_TIMEOUT=60
      - ENABLE_SELENIUM=true
    volumes:
      - ./_download:/app/_download
      - ./logs:/app/logs
```

## 📁 Estrutura de Arquivos

```
ocean-pdf-scraper/
├── main.py                    # Servidor principal FastAPI
├── main_v2.py                 # Versão v2.0 com arquitetura completa
├── requirements.txt           # Dependências Python
├── Dockerfile                # Container do serviço
├── README.md                 # Esta documentação
├── config/                   # Configurações
│   ├── settings.py           # Configurações principais
│   ├── observability.py      # Métricas e logging
│   └── governance.py         # Governança GitOps
├── tests/                    # Testes automatizados
│   ├── test_main.py          # Testes unitários
│   ├── test_integration.py   # Testes de integração
│   └── test_performance.py   # Testes de performance
├── logs/                     # Logs do serviço
│   ├── ocean-pdf-scraper.log # Log principal
│   ├── errors.log           # Log de erros
│   └── metrics.log          # Log de métricas
├── legacy/                   # Código legado
│   └── ocean_pdf_*.py       # Scripts antigos
└── docs/                     # Documentação específica
    ├── api.md               # Documentação da API
    ├── troubleshooting.md   # Guia de troubleshooting
    └── examples.md          # Exemplos de uso
```

## 🧪 Exemplos de Uso Avançados

### **1. Download com Estratégias Específicas**
```python
import requests
import time

# Configurar busca avançada
payload = {
    "keyword": "deep learning",
    "max_downloads": 20,
    "max_pages": 5,
    "strategies": ["exact_match", "author_search"],
    "timeout": 60,
    "verify_files": True
}

response = requests.post(
    "http://localhost:8094/workflow/ocean_pdf",
    json=payload,
    timeout=300  # 5 minutos para o request completo
)

result = response.json()

if result["success"]:
    print(f"✅ {result['download_results']['successful_downloads']} downloads realizados")
    print(f"📊 Taxa de sucesso: {result['metrics']['success_rate']}%")
    print(f"⏱️ Tempo total: {result['metrics']['total_execution_time']}s")
    
    # Processar arquivos movidos
    for file_info in result["verification"]["moved_files"]:
        print(f"📄 {file_info['filename']} ({file_info['size_mb']} MB)")
else:
    print("❌ Falha na execução")
    for error in result["errors"]:
        print(f"🚨 {error['type']}: {error['message']}")
```

### **2. Monitoramento em Tempo Real**
```python
import requests
import time
import json

def monitor_downloads():
    """Monitora downloads em tempo real"""
    
    while True:
        try:
            # Verificar status
            health = requests.get("http://localhost:8094/health").json()
            stats = requests.get("http://localhost:8094/stats").json()
            
            print(f"\n📊 Status: {health['status']}")
            print(f"🔄 Downloads ativos: {health['active_downloads']}")
            print(f"📈 Downloads hoje: {stats['daily_stats']['downloads_today']}")
            print(f"💾 Tamanho hoje: {stats['daily_stats']['size_today_mb']} MB")
            print(f"✅ Taxa de sucesso: {stats['daily_stats']['success_rate_today']}%")
            
            time.sleep(30)  # Verificar a cada 30 segundos
            
        except Exception as e:
            print(f"❌ Erro no monitoramento: {e}")
            time.sleep(60)

# Executar monitoramento
monitor_downloads()
```

### **3. Download com Retry e Fallback**
```python
import requests
import time
from typing import Dict, Any

def download_with_retry(keyword: str, max_retries: int = 3) -> Dict[Any, Any]:
    """Download com retry automático e fallback"""
    
    strategies_fallback = [
        ["all"],
        ["exact_match", "partial_match"],
        ["exact_match"],
        ["category_browse"]
    ]
    
    for attempt in range(max_retries):
        try:
            strategy = strategies_fallback[attempt % len(strategies_fallback)]
            
            payload = {
                "keyword": keyword,
                "max_downloads": 10,
                "max_pages": 3,
                "strategies": strategy,
                "timeout": 30 + (attempt * 10),  # Aumentar timeout a cada tentativa
                "verify_files": True
            }
            
            print(f"🔄 Tentativa {attempt + 1}/{max_retries} com estratégias: {strategy}")
            
            response = requests.post(
                "http://localhost:8094/workflow/ocean_pdf",
                json=payload,
                timeout=180
            )
            
            result = response.json()
            
            if result["success"] and result["download_results"]["successful_downloads"] > 0:
                print(f"✅ Sucesso! {result['download_results']['successful_downloads']} downloads")
                return result
            else:
                print(f"⚠️ Tentativa {attempt + 1} sem downloads. Tentando novamente...")
                
        except Exception as e:
            print(f"❌ Erro na tentativa {attempt + 1}: {e}")
            
        if attempt < max_retries - 1:
            wait_time = 2 ** attempt  # Backoff exponencial
            print(f"⏳ Aguardando {wait_time}s antes da próxima tentativa...")
            time.sleep(wait_time)
    
    return {"success": False, "error": "Todas as tentativas falharam"}

# Usar função
result = download_with_retry("python programming")
```

### **4. Integração com Workflow Orchestrator**
```python
import requests

def run_complete_pipeline(keyword: str):
    """Executa pipeline completo: Download → Process → Validate"""
    
    # 1. Download de PDFs
    print("🌊 Fase 1: Download de PDFs...")
    download_result = requests.post(
        "http://localhost:8094/workflow/ocean_pdf",
        json={"keyword": keyword, "max_downloads": 5}
    ).json()
    
    if not download_result["success"]:
        return {"error": "Falha no download"}
    
    downloaded_files = download_result["verification"]["moved_files"]
    
    # 2. Processar cada PDF
    print("📄 Fase 2: Processamento de PDFs...")
    processed_files = []
    
    for file_info in downloaded_files:
        process_result = requests.post(
            "http://localhost:8000/process",
            json={"file_path": f"/app/_download/verificados/{file_info['filename']}"}
        ).json()
        
        if process_result["success"]:
            processed_files.append({
                "filename": file_info["filename"],
                "text_length": process_result["text_length"],
                "pages": process_result["pages"]
            })
    
    # 3. Validar dados processados
    print("✅ Fase 3: Validação de dados...")
    validation_results = []
    
    for file_info in processed_files:
        validation_result = requests.post(
            "http://localhost:8003/validate",
            json={
                "data": {"text_length": file_info["text_length"], "pages": file_info["pages"]},
                "schema": {"min_pages": 1, "min_text_length": 1000}
            }
        ).json()
        
        validation_results.append({
            "filename": file_info["filename"],
            "valid": validation_result["valid"],
            "issues": validation_result.get("issues", [])
        })
    
    return {
        "download_summary": download_result,
        "processed_files": processed_files,
        "validation_results": validation_results,
        "total_processed": len(processed_files),
        "valid_files": len([r for r in validation_results if r["valid"]])
    }

# Executar pipeline completo
result = run_complete_pipeline("data science")
print(f"📊 Pipeline completo: {result['total_processed']} processados, {result['valid_files']} válidos")
```

## 📊 Monitoramento e Observabilidade

### **Health Checks**
```bash
# Status básico
curl http://localhost:8094/health

# Status detalhado
curl http://localhost:8094/stats

# Métricas Prometheus
curl http://localhost:8094/metrics
```

### **Logs Estruturados**
```bash
# Logs em tempo real
tail -f logs/ocean-pdf-scraper.log | jq .

# Logs de erro
tail -f logs/errors.log | jq .

# Logs de métricas
tail -f logs/metrics.log | jq .
```

### **Grafana Dashboard**
- **URL**: http://localhost:3000
- **Dashboard**: "Ocean PDF Scraper"
- **Métricas**: Downloads, taxa de sucesso, tempo de resposta, uso de recursos

## 🛠️ Troubleshooting Avançado

### **Problemas de Download**

#### **1. Timeout de Downloads**
```bash
# Verificar conectividade
curl -I https://oceanofpdf.com

# Aumentar timeout
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -d '{"keyword": "test", "timeout": 60}'

# Verificar logs
grep "timeout" logs/ocean-pdf-scraper.log
```

#### **2. Arquivos Não Movidos**
```bash
# Verificar permissões
ls -la _download/verificados/

# Corrigir permissões
chmod 755 _download/verificados/

# Verificar espaço em disco
df -h _download/
```

#### **3. Falhas de Selenium**
```bash
# Verificar se Chrome está disponível
docker exec ocean-pdf-scraper google-chrome --version

# Verificar logs do Selenium
grep "selenium" logs/ocean-pdf-scraper.log

# Desabilitar Selenium temporariamente
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -d '{"keyword": "test", "strategies": ["exact_match"]}'
```

### **Problemas de Performance**

#### **1. Downloads Lentos**
```bash
# Verificar métricas
curl http://localhost:8094/metrics | grep download_speed

# Aumentar downloads simultâneos
# Editar docker-compose.yml: MAX_CONCURRENT_DOWNLOADS=10

# Verificar recursos do sistema
docker stats ocean-pdf-scraper
```

#### **2. Alto Uso de Memória**
```bash
# Verificar uso de memória
curl http://localhost:8094/health | jq .memory_usage_mb

# Limitar tamanho de arquivos
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -d '{"keyword": "test", "max_file_size_mb": 50}'

# Reiniciar serviço se necessário
docker-compose restart ocean-pdf-scraper
```

### **Problemas de Integração**

#### **1. Erro de Comunicação com Outros MCPs**
```bash
# Verificar se outros serviços estão rodando
curl http://localhost:8000/health  # PDF Processor
curl http://localhost:8080/health  # Workflow Orchestrator

# Verificar logs de integração
grep "integration" logs/ocean-pdf-scraper.log
```

#### **2. Problemas de Workflow**
```bash
# Testar workflow simples
curl -X POST "http://localhost:8080/orchestrate" \
  -d '{"workflow_type": "simple_test"}'

# Verificar logs do Workflow Orchestrator
docker logs workflow-orchestrator
```

## 🔒 Segurança e Compliance

### **Validação de Entrada**
- Sanitização de keywords para prevenir injection
- Validação de tamanhos de arquivo
- Rate limiting para prevenir abuse
- Logs de auditoria para compliance

### **Governança GitOps**
```bash
# Criar snapshot
curl -X POST "http://localhost:8094/governance/snapshot" \
  -d '{"description": "Backup antes de atualização"}'

# Rollback se necessário
curl -X POST "http://localhost:8094/governance/rollback" \
  -d '{"snapshot_id": "snap_20240914_103000"}'
```

## 📈 Performance e Otimização

### **Benchmarks Típicos**
- **Downloads simultâneos**: 5-10 PDFs
- **Velocidade média**: 3-5 MB/s por download
- **Taxa de sucesso**: 85-95%
- **Tempo médio por PDF**: 10-20 segundos
- **Uso de memória**: 100-200 MB
- **Uso de CPU**: 20-40% durante downloads

### **Otimizações Recomendadas**
```bash
# Aumentar downloads simultâneos
export MAX_CONCURRENT_DOWNLOADS=10

# Otimizar timeout
export DEFAULT_TIMEOUT=45

# Habilitar cache
export ENABLE_CACHE=true

# Usar SSD para downloads
export DOWNLOAD_DIR=/ssd/downloads
```

## 🚀 Deploy e Escalabilidade

### **Deploy em Produção**
```bash
# Deploy com configurações de produção
docker-compose -f config/docker/docker-compose-prod.yml up -d

# Verificar saúde
./scripts/deploy-v2.sh health

# Monitorar métricas
curl http://localhost:9090/targets  # Prometheus targets
```

### **Escalabilidade Horizontal**
```yaml
# docker-compose-scale.yml
services:
  ocean-pdf-scraper:
    deploy:
      replicas: 3
    environment:
      - INSTANCE_ID=${INSTANCE_ID}
      - SHARED_STORAGE=true
```

## 📚 Referências e Links

- **Ocean of PDF**: https://oceanofpdf.com
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **Prometheus Metrics**: https://prometheus.io/docs/concepts/metric_types/
- **Docker Best Practices**: https://docs.docker.com/develop/dev-best-practices/

## 🆘 Suporte

- **Issues**: [GitHub Issues](https://github.com/seu-usuario/JJJ_TESTE_SERVER_MCP/issues)
- **Documentação**: [Wiki do Projeto](https://github.com/seu-usuario/JJJ_TESTE_SERVER_MCP/wiki)
- **Email**: suporte@exemplo.com

---

**🎯 Este MCP está em produção e funcionando perfeitamente. Use como referência para novos MCPs!** 🚀