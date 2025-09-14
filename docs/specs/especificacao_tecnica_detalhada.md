# Especificação Técnica Detalhada v2.0

**Versão:** 2.0

**Data:** 12 de Setembro de 2025

## 1. DSL v2.0 (Domain-Specific Language)

A DSL evolui para suportar a complexidade dos novos recursos, mantendo a legibilidade. A principal mudança é a introdução de uma estrutura de grafo para workflows complexos e a configuração explícita de colaboração multi-agente.

**Exemplo de DSL v2.0 para o fluxo Ocean PDF (agora com LangGraph):**

```yaml
workflow_name: ocean_pdf_extraction_v2
description: "Extrai dados de um PDF de licença ambiental usando um grafo de execução com validação e retentativas."
version: "2.0"

# Definição do Grafo de Execução (LangGraph)
graph:
  nodes:
    - name: analyze_pdf
      agent: research_analyst
      action: "Analisar a estrutura do PDF em {pdf_url} para determinar a melhor estratégia de extração."
      expected_output: "Um JSON com a recomendação da ferramenta e seletores."

    - name: execute_extraction
      agent: scraping_expert
      action: "Executar a extração de dados usando a ferramenta recomendada."
      expected_output: "Um JSON com os dados brutos extraídos."

    - name: validate_data
      agent: research_analyst
      action: "Validar os dados brutos, verificando a presença e o formato dos campos essenciais."
      expected_output: "Um JSON com o status da validação ('success' ou 'failure') e os erros encontrados."

    - name: finalize_and_calculate_roi
      agent: research_analyst
      action: "Estruturar os dados validados no formato final e calcular o ROI da operação."
      expected_output: "Um JSON final com os dados estruturados e metadados de ROI."

  edges:
    - from: __start__
      to: analyze_pdf
    - from: analyze_pdf
      to: execute_extraction
    - from: execute_extraction
      to: validate_data

  conditional_edges:
    - from: validate_data
      condition: "output.status == 'success'"
      to: finalize_and_calculate_roi
    - from: validate_data
      condition: "output.status == 'failure'"
      to: execute_extraction # Retentativa em caso de falha na validação

# Definição dos Agentes e Ferramentas (semelhante à v1)
resources:
  agents:
    # ...
  tools:
    # ...

# Configurações de Observabilidade e Testes
observability:
  tracing: true
  cost_tracking: true

testing:
  automated_tests: true
  validation_rules:
    - "output.final_data.licenca != null"
    - "output.metadata.roi > 0"
```

## 2. Especificação das APIs (v2.0)

As APIs são expandidas para incluir os novos serviços.

### 2.1. Serviço de AgentOps

- **Descrição**: Coleta e expõe dados de observabilidade.
- **Endpoint Base**: `/api/agentops`

#### Endpoints:

- **`GET /traces/{execution_id}`**: Retorna o trace completo de uma execução de workflow.
- **`GET /metrics/costs`**: Retorna métricas de custo por agente, workflow ou período.
- **`GET /metrics/performance`**: Retorna métricas de latência, taxa de sucesso, etc.

### 2.2. Serviço de Deployment

- **Descrição**: Gerencia o ciclo de vida dos deployments.
- **Endpoint Base**: `/api/deployments`

#### Endpoints:

- **`POST /deploy`**: Inicia um novo deployment (Canary ou Blue-Green) a partir de um commit Git.
- **`POST /rollback/{deployment_id}`**: Inicia um rollback para a versão estável anterior.
- **`GET /status/{deployment_id}`**: Monitora o status de um deployment em andamento.

### 2.3. Serviço de Roteamento Inteligente

- **Descrição**: Fornece recomendações de ferramentas.
- **Endpoint Base**: `/api/routing`

#### Endpoints:

- **`POST /select_tool`**: Recebe uma query de usuário e retorna a ferramenta (MCP) mais relevante.
    - **Request Body**: `{ "query": "Preciso extrair uma tabela de um PDF escaneado." }`
    - **Response**: `{ "tool_name": "form_recognizer_ocr", "confidence": 0.92 }`


