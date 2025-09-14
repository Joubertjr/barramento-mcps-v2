# Configuração e Uso do SonarQube

## Visão Geral

Este documento descreve como configurar e usar o SonarQube para análise de qualidade de código no projeto JJJ Teste Server MCP.

## Pré-requisitos

- Docker e Docker Compose instalados
- Porta 9000 disponível no sistema

## Instalação e Configuração

### 1. Iniciar o SonarQube

```bash
# Navegar para o diretório de configuração
cd config/docker

# Iniciar os serviços
docker-compose -f docker-compose-sonar.yml up -d

# Verificar se os containers estão rodando
docker-compose -f docker-compose-sonar.yml ps
```

### 2. Acessar a Interface Web

- URL: http://localhost:9000
- Usuário padrão: `admin`
- Senha padrão: `admin`

**⚠️ IMPORTANTE**: Altere a senha padrão no primeiro login!

### 3. Configurar o Projeto

1. Faça login no SonarQube
2. Vá em "Projects" > "Create Project"
3. Escolha "Manually"
4. Configure:
   - Project Key: `jjj-teste-server-mcp`
   - Display Name: `JJJ Teste Server MCP`
5. Gere um token de autenticação

## Análise de Código

### Análise Local

```bash
# Instalar o SonarScanner
# No macOS com Homebrew:
brew install sonar-scanner

# Executar análise
sonar-scanner \
  -Dsonar.projectKey=jjj-teste-server-mcp \
  -Dsonar.sources=src/ \
  -Dsonar.host.url=http://localhost:9000 \
  -Dsonar.login=SEU_TOKEN_AQUI
```

### Análise com Docker

```bash
# Executar análise usando container Docker
docker run --rm \
  -v $(pwd):/usr/src \
  -w /usr/src \
  sonarsource/sonar-scanner-cli \
  -Dsonar.projectKey=jjj-teste-server-mcp \
  -Dsonar.sources=src/ \
  -Dsonar.host.url=http://host.docker.internal:9000 \
  -Dsonar.login=SEU_TOKEN_AQUI
```

## Configurações do Projeto

O arquivo `sonar-project.properties` já está configurado com:

- Exclusões de diretórios de teste e ambientes virtuais
- Configurações específicas para Python
- Caminhos para relatórios de cobertura e testes

## Comandos Úteis

### Gerenciamento dos Containers

```bash
# Parar os serviços
docker-compose -f config/docker/docker-compose-sonar.yml down

# Parar e remover volumes (CUIDADO: apaga todos os dados)
docker-compose -f config/docker/docker-compose-sonar.yml down -v

# Ver logs
docker-compose -f config/docker/docker-compose-sonar.yml logs -f

# Reiniciar apenas o SonarQube
docker-compose -f config/docker/docker-compose-sonar.yml restart sonarqube
```

### Backup e Restore

```bash
# Backup dos volumes
docker run --rm -v sonarqube_data:/data -v $(pwd):/backup alpine tar czf /backup/sonarqube_data_backup.tar.gz -C /data .

# Restore dos volumes
docker run --rm -v sonarqube_data:/data -v $(pwd):/backup alpine tar xzf /backup/sonarqube_data_backup.tar.gz -C /data
```

## Integração com CI/CD

### GitHub Actions (exemplo)

```yaml
name: SonarQube Analysis
on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  sonarqube:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: SonarQube Scan
      uses: sonarqube-quality-gate-action@master
      env:
        SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
        SONAR_HOST_URL: ${{ secrets.SONAR_HOST_URL }}
```

## Troubleshooting

### Problemas Comuns

1. **Erro de memória**: Aumente a memória disponível para o Docker
2. **Porta ocupada**: Verifique se a porta 9000 está livre
3. **Timeout na análise**: Aumente o timeout nas configurações

### Logs e Debug

```bash
# Ver logs detalhados
docker-compose -f config/docker/docker-compose-sonar.yml logs sonarqube

# Verificar status dos serviços
docker-compose -f config/docker/docker-compose-sonar.yml ps
```

## Recursos Adicionais

- [Documentação Oficial do SonarQube](https://docs.sonarqube.org/)
- [SonarQube Community Edition](https://www.sonarqube.org/downloads/)
- [SonarScanner CLI](https://docs.sonarqube.org/latest/analysis/scan/sonarscanner/)
