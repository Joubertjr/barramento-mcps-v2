# 🐙 GitHub Integration MCP Server v2.0

**Status:** ✅ Implementado  
**Versão:** 2.0.0  
**Porta:** 8009

## 🎯 Visão Geral

O **GitHub Integration MCP Server** é um serviço completo de integração com GitHub para o Barramento de MCPs v2.0. Ele permite gerenciar repositórios, fazer upload de projetos, monitorar issues e PRs, e automatizar workflows de CI/CD.

## ✨ Funcionalidades

### 🔧 **Operações GitHub**
- ✅ **Gerenciamento de Repositórios** - Criar, listar e obter informações
- ✅ **Upload Completo de Projetos** - Upload automatizado com Git
- ✅ **Monitoramento de Issues** - Listar e acompanhar issues
- ✅ **Gerenciamento de PRs** - Monitorar pull requests
- ✅ **Workflows GitHub Actions** - Criar e gerenciar workflows
- ✅ **Commits e Histórico** - Acessar histórico de commits

### 🏗️ **Arquitetura v2.0**
- ✅ **Observabilidade Nativa** - Métricas Prometheus integradas
- ✅ **Governança GitOps** - Políticas de qualidade automatizadas
- ✅ **Testes Automatizados** - Framework de testes completo
- ✅ **Deploy Inteligente** - Pipeline automatizado
- ✅ **Segurança** - Validação de arquivos e secrets

## 🚀 Como Usar

### 1. **Configuração Inicial**

```bash
# Configurar variáveis de ambiente
export GITHUB_TOKEN=seu_token_github
export GITHUB_USERNAME=seu_usuario

# Ou criar arquivo .env
cp config.env.example .env
# Editar .env com suas credenciais
```

### 2. **Iniciar o Serviço**

```bash
# Usar Docker Compose
docker-compose -f ../../config/docker/docker-compose-v2.yml up github-integration-mcp-v2

# Ou executar diretamente
cd src/mcp-servers/github-integration
python main.py
```

### 3. **Usar a API**

```bash
# Verificar saúde do serviço
curl http://localhost:8009/health

# Listar repositórios
curl "http://localhost:8009/repositories/seu-usuario"

# Obter informações de um repositório
curl "http://localhost:8009/repositories/seu-usuario/nome-repo"

# Listar issues
curl "http://localhost:8009/repositories/seu-usuario/nome-repo/issues"

# Listar pull requests
curl "http://localhost:8009/repositories/seu-usuario/nome-repo/pull-requests"
```

### 4. **Upload de Projeto Completo**

```bash
# Upload via API
curl -X POST "http://localhost:8009/upload/project" \
  -H "Content-Type: application/json" \
  -d '{
    "repo_name": "meu-projeto",
    "description": "Descrição do projeto",
    "private": false
  }'

# Ou usar script automatizado
./scripts/upload_project_to_github.sh meu-projeto "Descrição" false
```

## 📊 Endpoints da API

### **Informações Gerais**
- `GET /` - Informações do serviço
- `GET /health` - Health check
- `GET /metrics` - Métricas do serviço

### **Repositórios**
- `GET /repositories/{owner}` - Listar repositórios
- `GET /repositories/{owner}/{repo}` - Obter repositório
- `POST /repositories/{owner}/{repo}/clone` - Clonar repositório

### **Issues e PRs**
- `GET /repositories/{owner}/{repo}/issues` - Listar issues
- `GET /repositories/{owner}/{repo}/pull-requests` - Listar PRs
- `GET /repositories/{owner}/{repo}/workflows` - Listar workflows
- `GET /repositories/{owner}/{repo}/commits` - Listar commits

### **Upload e Deploy**
- `POST /upload/project` - Upload completo de projeto
- `GET /upload/status/{upload_id}` - Status do upload
- `POST /mcps/{mcp_name}/deployment` - Criar deployment

### **Sincronização**
- `GET /workflow/mcp-sync` - Sincronizar MCPs com GitHub

## 🔧 Configurações

### **Variáveis de Ambiente**

```bash
# Obrigatórias
GITHUB_TOKEN=seu_token_github
GITHUB_USERNAME=seu_usuario

# Opcionais
SERVICE_PORT=8009
METRICS_PORT=8110
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=100
UPLOAD_TIMEOUT_SECONDS=300
MAX_CONCURRENT_UPLOADS=3
```

### **Configurações de Segurança**

```bash
# Tipos de arquivo permitidos
ALLOWED_FILE_TYPES=.py,.md,.txt,.yml,.yaml,.json,.dockerfile,.gitignore

# Tipos de arquivo bloqueados
BLOCKED_FILE_TYPES=.env,.key,.pem,.p12,.pfx,.jks

# Habilitar scan de segurança
ENABLE_SECURITY_SCAN=true
```

## 📈 Métricas e Observabilidade

### **Métricas Prometheus**

```prometheus
# Contadores
github_api_calls_total{operation="get_repo"}
github_repositories_created_total
github_upload_operations_total
github_errors_total{error_type="api_error"}

# Histogramas
github_clone_duration_seconds
github_upload_duration_seconds
github_api_response_time_seconds

# Gauges
github_active_uploads
github_repositories_count
github_issues_count
```

### **Logs Estruturados**

```json
{
  "timestamp": "2024-09-14T13:47:00.000Z",
  "level": "info",
  "event": "github_operation",
  "operation": "create_repository",
  "status": "success",
  "duration_seconds": 2.5,
  "service": "github-integration"
}
```

## 🛡️ Governança e Segurança

### **Políticas Implementadas**

- ✅ **Security Scan** - Verificação de secrets e vulnerabilidades
- ✅ **Code Quality** - Cobertura de testes e documentação
- ✅ **Dependency Check** - Verificação de dependências vulneráveis
- ✅ **License Compliance** - Verificação de licenças

### **Snapshots Automáticos**

```python
# Criar snapshot de deployment
snapshot_id = governance.create_deployment_snapshot(mcp_name, config)

# Criar snapshot de repositório
snapshot_id = governance.create_repository_snapshot(repo_name, data)
```

## 🧪 Testes

### **Executar Testes**

```bash
# Testes unitários
pytest tests/test_main.py -v

# Testes de integração
pytest tests/test_integration.py -v

# Cobertura de código
pytest tests/ -v --cov=. --cov-report=html
```

### **Tipos de Teste**

- **Unitários** - Funções individuais
- **Integração** - Comunicação com GitHub API
- **Performance** - Benchmarks de upload
- **Security** - Validação de políticas

## 🚀 Deploy

### **Docker**

```bash
# Build da imagem
docker build -t github-integration-mcp-v2 .

# Executar container
docker run -p 8009:8009 \
  -e GITHUB_TOKEN=seu_token \
  -e GITHUB_USERNAME=seu_usuario \
  github-integration-mcp-v2
```

### **Docker Compose**

```bash
# Iniciar com todos os serviços
docker-compose -f ../../config/docker/docker-compose-v2.yml up -d

# Apenas GitHub Integration
docker-compose -f ../../config/docker/docker-compose-v2.yml up github-integration-mcp-v2
```

## 📋 Exemplos de Uso

### **1. Upload Completo de Projeto**

```python
import requests

# Upload do projeto
response = requests.post("http://localhost:8009/upload/project", json={
    "repo_name": "barramento-mcps-v2",
    "description": "Barramento de MCPs v2.0 - Sistema completo",
    "private": False
})

print(f"Upload iniciado: {response.json()}")
```

### **2. Monitorar Issues**

```python
# Listar issues abertas
issues = requests.get("http://localhost:8009/repositories/usuario/repo/issues?state=open")

for issue in issues.json()["issues"]:
    print(f"Issue #{issue['number']}: {issue['title']}")
```

### **3. Sincronizar MCPs**

```python
# Sincronizar MCPs locais com GitHub
sync_result = requests.get("http://localhost:8009/workflow/mcp-sync")

print(f"MCPs sincronizados: {sync_result.json()['total_synced']}")
```

## 🔍 Troubleshooting

### **Problemas Comuns**

1. **Token GitHub inválido**
   ```bash
   # Verificar token
   curl -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user
   ```

2. **Rate limit excedido**
   ```bash
   # Verificar rate limit
   curl -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/rate_limit
   ```

3. **Upload falha**
   ```bash
   # Verificar logs
   docker logs github-integration-mcp-v2
   ```

### **Logs e Debug**

```bash
# Logs em tempo real
docker logs -f github-integration-mcp-v2

# Métricas
curl http://localhost:8009/metrics

# Health check
curl http://localhost:8009/health
```

## 📚 Documentação Adicional

- [GitHub API Documentation](https://docs.github.com/en/rest)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Prometheus Metrics](https://prometheus.io/docs/concepts/metric_types/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](../../LICENSE) para detalhes.

---

**🐙 GitHub Integration MCP Server v2.0 - Conectando seu projeto ao GitHub!**
