# SonarQube - Configuração Docker

## Arquivos de Configuração

- `docker-compose-sonar.yml` - Configuração do Docker Compose para SonarQube
- `README_SONAR.md` - Este arquivo de documentação

## Serviços Incluídos

### SonarQube
- **Imagem**: `sonarqube:latest`
- **Porta**: 9000
- **Container**: `sonarqube`

### PostgreSQL
- **Imagem**: `postgres:15-alpine`
- **Container**: `sonarqube-postgres`
- **Banco**: `sonar`
- **Usuário**: `sonar`
- **Senha**: `sonar`

## Volumes Persistentes

- `sonarqube_data` - Dados do SonarQube
- `sonarqube_logs` - Logs do SonarQube
- `sonarqube_extensions` - Extensões do SonarQube
- `postgres_data` - Dados do PostgreSQL

## Comandos Rápidos

```bash
# Iniciar
docker-compose -f docker-compose-sonar.yml up -d

# Parar
docker-compose -f docker-compose-sonar.yml down

# Ver logs
docker-compose -f docker-compose-sonar.yml logs -f

# Status
docker-compose -f docker-compose-sonar.yml ps
```

## Acesso

- **URL**: http://localhost:9000
- **Usuário**: admin
- **Senha**: admin (alterar no primeiro login)

## Script de Gerenciamento

Use o script `../../scripts/sonar.sh` para facilitar o gerenciamento:

```bash
./scripts/sonar.sh start    # Iniciar
./scripts/sonar.sh stop     # Parar
./scripts/sonar.sh status   # Status
./scripts/sonar.sh logs     # Logs
./scripts/sonar.sh scan     # Análise
```
