# 📁 Estrutura Completa do Código Fonte - Barramento MCP v2.0

**Versão:** 2.0.0  
**Status:** ✅ Arquitetura Completa Implementada  
**Última Atualização:** 14 de Setembro de 2024

## 🎯 Visão Geral da Arquitetura

O diretório `src/` contém toda a implementação do **Barramento de MCPs v2.0**, uma arquitetura moderna de microserviços especializados em processamento de dados e orquestração de workflows.

## 🏗️ Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                    BARRAMENTO MCP v2.0                         │
├─────────────────────────────────────────────────────────────────┤
│  🌐 Gateway Layer     │  📊 Observability Layer                │
│  🔄 Orchestration     │  🛡️ Governance Layer                   │
│  📋 Service Discovery │  🧪 Testing & Quality                  │
├─────────────────────────────────────────────────────────────────┤
│  🎯 MCP Servers Layer (Microservices Especializados)          │
│  📄 PDF Processing    │  🌊 Web Scraping                       │
│  📝 Content Analysis  │  ✅ Data Validation                    │
└─────────────────────────────────────────────────────────────────┘
```

## 📁 Estrutura Detalhada por Pasta

### 🌊 **mcp-servers/** - Servidores MCP Especializados
**Função:** Microserviços especializados em tarefas específicas de processamento

```
mcp-servers/
├── 🌊 ocean-pdf-scraper/     # ⭐ REFERÊNCIA - Scraping Ocean of PDF
├── 📄 pdf-processor/         # Processamento e extração de PDFs
├── 🌐 web-scraper/          # Scraping web genérico
├── 📝 markdown-processor/   # Processamento de Markdown
├── ✅ data-validator/       # Validação de dados e estruturas
└── 📋 MCP_TEMPLATE/         # Template padrão para novos MCPs
```

**Características:**
- **FastAPI** para APIs REST
- **Observabilidade nativa** (Prometheus + Logging)
- **Governança GitOps** com snapshots
- **Testes automatizados** completos
- **Docker containers** isolados

**Portas:**
- Ocean PDF Scraper: `8094`
- PDF Processor: `8000`
- Web Scraper: `8001`
- Markdown Processor: `8002`
- Data Validator: `8003`

### 🔄 **workflow-service/** - Orquestrador de Workflows
**Função:** Coordena e executa workflows complexos entre múltiplos MCPs

**Funcionalidades:**
- **Orquestração** de workflows multi-MCP
- **Análise e agregação** de resultados
- **Monitoramento** de status de todos os MCPs
- **Retry automático** em caso de falhas

**Porta:** `8080`

### 🌐 **routing-service/** - Serviço de Roteamento Inteligente
**Função:** Seleciona automaticamente o melhor MCP para cada tarefa

**Funcionalidades:**
- **Seleção inteligente** de MCPs baseada em embeddings
- **Load balancing** entre MCPs similares
- **Cache de decisões** para otimização
- **Fallback automático** em caso de falha

**Porta:** `8009`

### 📋 **catalog-service/** - Catálogo de MCPs
**Função:** Gerencia o registro e descoberta de todos os MCPs disponíveis

**Funcionalidades:**
- **Registro automático** de novos MCPs
- **Descoberta de serviços** via service discovery
- **Versionamento** de MCPs
- **Health checks** automáticos

**Porta:** `8008`

### 🛡️ **governance-service/** - Governança GitOps
**Função:** Gerencia políticas de qualidade, compliance e versionamento

**Funcionalidades:**
- **Snapshots automáticos** de configurações
- **Políticas de qualidade** automatizadas
- **Rollback** em caso de problemas
- **Auditoria** completa de mudanças

**Porta:** `8007`

### 🚀 **deployment-service/** - Serviço de Deploy
**Função:** Gerencia deployments, scaling e atualizações dos MCPs

**Funcionalidades:**
- **Deploy automatizado** de MCPs
- **Auto-scaling** baseado em métricas
- **Blue-green deployments**
- **Rollback automático** em falhas

**Porta:** `8006`

### 📊 **analytics-service/** - Serviço de Analytics
**Função:** Coleta, processa e analisa métricas de todos os serviços

**Funcionalidades:**
- **Coleta de métricas** de todos os MCPs
- **Análise de performance** e tendências
- **Alertas inteligentes** baseados em ML
- **Dashboards** dinâmicos

**Porta:** `8005`

### 🧪 **testing-service/** - Serviço de Testes
**Função:** Executa testes automatizados e validações de qualidade

**Funcionalidades:**
- **Testes unitários** automatizados
- **Testes de integração** entre MCPs
- **Testes de performance** e carga
- **Validação de qualidade** de código

**Porta:** `8004`

### 🔍 **agentops-service/** - Serviço de AgentOps
**Função:** Gerencia operações de agentes de IA e integração com LLMs

**Funcionalidades:**
- **Integração com LLMs** (OpenAI, Anthropic)
- **Gestão de prompts** e templates
- **Orquestração de agentes** de IA
- **Monitoramento** de custos e performance

**Porta:** `8010`

### 🔧 **shared/** - Componentes Compartilhados
**Função:** Bibliotecas, utilitários e componentes reutilizáveis

**Componentes:**
- **MCP Client** - Cliente para comunicação entre MCPs
- **Observability Utils** - Utilitários de métricas e logging
- **Governance Utils** - Utilitários de governança
- **Common Models** - Modelos de dados compartilhados

### 📁 **legacy/** - Código Legado
**Função:** Código antigo organizado para referência e migração

**Conteúdo:**
- **35 arquivos** de código legado
- **Scripts de migração** para nova arquitetura
- **Documentação** de mudanças

### 🧪 **tests/** - Testes de Integração
**Função:** Testes end-to-end e de integração do sistema completo

**Tipos de Teste:**
- **Testes de integração** entre MCPs
- **Testes de workflow** completo
- **Testes de performance** e carga
- **Testes de observabilidade**

## 📊 Status de Implementação

| Serviço | Status | Funcionalidade | Observabilidade | Governança | Testes |
|---------|--------|----------------|-----------------|------------|---------|
| **Ocean PDF Scraper** | ✅ **Produção** | 100% | 100% | 100% | 100% |
| **PDF Processor** | ✅ **Arquitetura** | 90% | 100% | 100% | 80% |
| **Workflow Orchestrator** | ✅ **Implementado** | 85% | 100% | 100% | 75% |
| **Routing Service** | 🔄 **Desenvolvimento** | 60% | 90% | 90% | 60% |
| **Outros Serviços** | 🔄 **Desenvolvimento** | 60% | 90% | 90% | 60% |

## 🚀 Como Usar

### **🌊 Ocean PDF Scraper (Produção)**
```bash
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -d '{"keyword": "data science", "max_downloads": 5}'
```

### **📄 PDF Processor (Arquitetura)**
```bash
curl -X POST "http://localhost:8000/process" \
  -d '{"file_path": "/app/_download/verificados/livro.pdf"}'
```

### **🔄 Workflow Orchestrator (Implementado)**
```bash
curl -X POST "http://localhost:8080/orchestrate" \
  -d '{"workflow_type": "pdf_processing_pipeline"}'
```

## 🔧 Deploy e Configuração

### **Deploy Completo**
```bash
docker-compose -f config/docker/docker-compose-v2.yml up -d
./scripts/deploy-v2.sh status
```

### **Deploy Individual**
```bash
cd src/mcp-servers/ocean-pdf-scraper
docker-compose up -d
```

## 📊 Monitoramento

### **Health Checks**
- **Ocean PDF Scraper**: http://localhost:8094/health
- **PDF Processor**: http://localhost:8000/health
- **Workflow Orchestrator**: http://localhost:8080/health

### **Métricas Prometheus**
- **URL**: http://localhost:9090
- **Targets**: http://localhost:9090/targets

### **Dashboards Grafana**
- **URL**: http://localhost:3000
- **Login**: admin/admin

## 🧪 Testes

### **Executar Testes**
```bash
cd src/mcp-servers/ocean-pdf-scraper
pytest tests/ -v --cov=.
```

### **Cobertura de Testes**
- **Ocean PDF Scraper**: 95%
- **PDF Processor**: 85%
- **Workflow Orchestrator**: 80%

## 🛡️ Governança

### **Snapshots Automáticos**
- **Configurações**: Snapshots de configurações
- **Código**: Versionamento de código
- **Rollback**: Recuperação rápida

### **Políticas de Qualidade**
- **Code Quality**: PEP 8, type hints
- **Security**: Scan de vulnerabilidades
- **Performance**: SLA de resposta

## 🚀 Próximos Passos

### **Fase 1: Completar Serviços**
- [ ] Finalizar Routing Service
- [ ] Completar Catalog Service
- [ ] Implementar Governance Service

### **Fase 2: Expandir MCPs**
- [ ] Implementar Image Processor
- [ ] Criar Data Analyzer
- [ ] Desenvolver AI Agent

### **Fase 3: Otimizações**
- [ ] Machine Learning para routing
- [ ] Auto-scaling inteligente
- [ ] Cache distribuído

## 🆘 Troubleshooting

### **Serviço não responde**
```bash
curl http://localhost:PORT/health
docker logs SERVICE_NAME
docker-compose restart SERVICE_NAME
```

### **Erro de comunicação**
```bash
./scripts/deploy-v2.sh status
grep "integration" logs/SERVICE_NAME.log
```

## 📚 Documentação Específica

- **Ocean PDF Scraper**: [mcp-servers/ocean-pdf-scraper/README.md](mcp-servers/ocean-pdf-scraper/README.md)
- **PDF Processor**: [mcp-servers/pdf-processor/README.md](mcp-servers/pdf-processor/README.md)
- **Template MCP**: [mcp-servers/MCP_TEMPLATE/README.md](mcp-servers/MCP_TEMPLATE/README.md)

---

**🎯 Esta documentação fornece uma visão completa de toda a estrutura do código fonte do Barramento MCP v2.0!** 🚀