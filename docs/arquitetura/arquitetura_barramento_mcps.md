# Arquitetura v2.0 - Barramento de MCPs Melhorado

**Versão:** 2.0

**Data:** 12 de Setembro de 2025

## 1. Visão Geral das Melhorias

Esta versão incorpora os insights do estudo de mercado e da análise competitiva, evoluindo nossa arquitetura para um **Meta-Framework Inteligente** com observabilidade nativa, governança GitOps e capacidades avançadas de orquestração multi-agente.

### Principais Evoluções:

- **Orquestração Híbrida**: Suporte nativo a **LangGraph** para workflows complexos (com loops, condicionais e controle de estado robusto) e **CrewAI** para orquestração multi-agente mais simples.
- **AgentOps Nativo**: Um novo **Serviço de AgentOps** dedicado à observabilidade, incluindo tracing distribuído, análise de custos em tempo real e detecção de anomalias.
- **Governança GitOps**: O **Serviço de Catálogo** e o **Serviço de Governança** são aprimorados para operar com um modelo GitOps, tratando configurações de agentes e políticas como código, com versionamento, branches, pull requests e snapshots imutáveis.
- **DSL v2.0**: A Domain-Specific Language é estendida para suportar nativamente workflows condicionais, loops, tratamento de exceções e padrões de colaboração multi-agente.
- **Inteligência Adaptativa**: Um novo **Serviço de Roteamento Inteligente** que utiliza embeddings semânticos para selecionar dinamicamente a melhor ferramenta (MCP) para uma determinada tarefa, aprendendo com os resultados para otimização contínua.

## 2. Modelo de Arquitetura C4 (v2.0)

### 2.1. Nível 1: Diagrama de Contexto do Sistema (Inalterado)

O contexto geral do sistema permanece o mesmo, com o Barramento de MCPs no centro do ecossistema de automação.

### 2.2. Nível 2: Diagrama de Contêineres (v2.0)

A principal mudança é a adição de novos microsserviços especializados para suportar as capacidades avançadas.

- **Serviços Adicionados**:
    - **11. Serviço de AgentOps**: Coleta e processa toda a telemetria da plataforma, fornecendo dashboards de performance, custo e qualidade.
    - **12. Serviço de Testes de Prompt**: Executa testes automatizados (regressão, A/B) em MCPs antes da publicação.
    - **13. Serviço de Deployment**: Gerencia o ciclo de vida dos deployments usando estratégias de Canary e Blue-Green, integrado ao Git.
    - **14. Serviço de Roteamento Inteligente**: Fornece endpoints para seleção de ferramentas baseada em semântica.

- **Serviços Evoluídos**:
    - **Serviço de Workflow (v2.0)**: Agora integra um motor LangGraph para orquestrações complexas.
    - **Serviço de Catálogo (v2.0)**: Passa a ser apoiado por um repositório Git para versionamento de MCPs.
    - **Serviço de Governança (v2.0)**: Lê políticas diretamente de um repositório Git (Políticas como Código).

### 2.3. Nível 3: Diagrama de Componentes (Exemplo: Serviço de Workflow v2.0)

O Serviço de Workflow é significativamente aprimorado.

- **Componentes Adicionados/Modificados**:
    - **Orquestrador Híbrido**: Capaz de invocar tanto o motor **LangGraph** (para grafos de estado) quanto o motor **CrewAI** (para equipes simples).
    - **Cliente de Roteamento Inteligente**: Consulta o **Serviço de Roteamento Inteligente** para decidir qual ferramenta usar.
    - **Cliente de AgentOps**: Envia traces e métricas detalhadas para o **Serviço de AgentOps** a cada passo da execução.

### 2.4. Nível 4: Diagrama de Código (Exemplo: Orquestrador Híbrido)

```python
# Exemplo da nova estrutura de orquestração

class HybridOrchestrator:
    def __init__(self, lang_graph_engine, crew_ai_engine, agent_ops_client):
        self.lang_graph_engine = lang_graph_engine
        self.crew_ai_engine = crew_ai_engine
        self.agent_ops = agent_ops_client

    def execute_workflow(self, workflow_definition: dict):
        # O AgentOps envolve toda a execução para tracing
        with self.agent_ops.trace_execution(workflow_definition['name']) as trace:
            # Decide qual motor usar com base na complexidade da DSL
            if self._is_graph_based(workflow_definition):
                trace.add_event("Using LangGraph engine")
                result = self.lang_graph_engine.run(workflow_definition)
            else:
                trace.add_event("Using CrewAI engine")
                result = self.crew_ai_engine.run(workflow_definition)

            trace.set_result(result)
            return result

    def _is_graph_based(self, definition: dict) -> bool:
        # Verifica se a DSL contém nós, arestas, condicionais, etc.
        return 'nodes' in definition and 'edges' in definition
```


