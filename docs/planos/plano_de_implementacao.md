# Plano de Implementação e Roadmap v2.0

**Versão:** 2.0

**Data:** 12 de Setembro de 2025

## 1. Filosofia de Implementação (v2.0)

A implementação da v2.0 seguirá uma abordagem de **migração gradual e sem interrupções**. Manteremos a compatibilidade com a v1.0 enquanto introduzimos os novos serviços e funcionalidades. O foco é em habilitar os recursos avançados de forma incremental, permitindo que os workflows existentes continuem operando e sejam migrados de forma planejada.

## 2. Roadmap de Implementação (v2.0)

### Fase 1: Fundação da v2.0 (4 semanas)

- **Objetivo**: Implementar a infraestrutura e os serviços base da v2.0, operando em paralelo com a v1.0. Foco em observabilidade e governança aprimorada.

### Fase 2: Migração e Adoção (6 semanas)

- **Objetivo**: Migrar os workflows existentes para a nova arquitetura (LangGraph), adotar a DSL v2.0 e começar a utilizar os recursos de inteligência adaptativa.

### Fase 3: Otimização e Expansão (4 semanas)

- **Objetivo**: Descomissionar os componentes legados da v1.0, otimizar a performance e o custo da plataforma v2.0 e expandir o ecossistema de ferramentas e agentes.

## 3. Detalhamento da Fase 1 (Fundação da v2.0)

**Foco**: Construir os novos microsserviços e integrá-los de forma não-intrusiva.

### Sprint 1: Observabilidade Nativa

- **[Épico 1]**: Implementar o **Serviço de AgentOps**.
- **[História 1.1]**: Desenvolver o coletor de traces (baseado em OpenTelemetry).
- **[História 1.2]**: Criar o dashboard inicial de custos e performance (usando Grafana).
- **[História 1.3]**: Integrar o Serviço de Workflow (v1.0) para enviar telemetria básica ao AgentOps.

### Sprint 2: Governança GitOps

- **[Épico 2]**: Evoluir o **Serviço de Catálogo** e **Governança** para o modelo GitOps.
- **[História 2.1]**: Configurar um repositório Git para armazenar definições de MCPs e políticas.
- **[História 2.2]**: Implementar a sincronização automática entre o repositório Git e os serviços.
- **[História 2.3]**: Desenvolver o fluxo de Pull Request para aprovação de novos MCPs.

### Sprint 3: Orquestração Avançada

- **[Épico 3]**: Implementar o suporte a **LangGraph** no Serviço de Workflow.
- **[História 3.1]**: Adicionar o motor LangGraph como uma opção de orquestração.
- **[História 3.2]**: Implementar o parser para a nova estrutura de grafo da DSL v2.0.
- **[História 3.3]**: Criar um workflow de exemplo usando LangGraph para validação.

### Sprint 4: Inteligência e Deployment

- **[Épico 4]**: Implementar os serviços de **Roteamento Inteligente** e **Deployment**.
- **[História 4.1]**: Desenvolver o endpoint de seleção de ferramentas com embeddings semânticos.
- **[História 4.2]**: Criar o pipeline de deployment Canary automatizado.
- **[História 4.3]**: Integrar o pipeline de deployment com o fluxo de aprovação GitOps.

