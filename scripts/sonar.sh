#!/bin/bash

# Script para gerenciar o SonarQube
# Uso: ./scripts/sonar.sh [start|stop|restart|status|logs|scan]

SONAR_COMPOSE_FILE="config/docker/docker-compose-sonar.yml"
PROJECT_KEY="jjj-teste-server-mcp"
SONAR_URL="http://localhost:9000"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para imprimir mensagens coloridas
print_message() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

# Função para verificar se o Docker está rodando
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_message $RED "❌ Docker não está rodando. Por favor, inicie o Docker primeiro."
        exit 1
    fi
}

# Função para iniciar o SonarQube
start_sonar() {
    print_message $BLUE "🚀 Iniciando SonarQube..."
    check_docker
    
    if [ ! -f "$SONAR_COMPOSE_FILE" ]; then
        print_message $RED "❌ Arquivo docker-compose não encontrado: $SONAR_COMPOSE_FILE"
        exit 1
    fi
    
    docker-compose -f "$SONAR_COMPOSE_FILE" up -d
    
    if [ $? -eq 0 ]; then
        print_message $GREEN "✅ SonarQube iniciado com sucesso!"
        print_message $YELLOW "🌐 Acesse: $SONAR_URL"
        print_message $YELLOW "👤 Usuário: admin | Senha: admin"
        print_message $BLUE "⏳ Aguarde alguns minutos para o SonarQube inicializar completamente..."
    else
        print_message $RED "❌ Erro ao iniciar o SonarQube"
        exit 1
    fi
}

# Função para parar o SonarQube
stop_sonar() {
    print_message $BLUE "🛑 Parando SonarQube..."
    check_docker
    
    docker-compose -f "$SONAR_COMPOSE_FILE" down
    
    if [ $? -eq 0 ]; then
        print_message $GREEN "✅ SonarQube parado com sucesso!"
    else
        print_message $RED "❌ Erro ao parar o SonarQube"
        exit 1
    fi
}

# Função para reiniciar o SonarQube
restart_sonar() {
    print_message $BLUE "🔄 Reiniciando SonarQube..."
    stop_sonar
    sleep 2
    start_sonar
}

# Função para verificar status
status_sonar() {
    print_message $BLUE "📊 Status do SonarQube:"
    check_docker
    
    docker-compose -f "$SONAR_COMPOSE_FILE" ps
}

# Função para mostrar logs
logs_sonar() {
    print_message $BLUE "📋 Logs do SonarQube:"
    check_docker
    
    docker-compose -f "$SONAR_COMPOSE_FILE" logs -f
}

# Função para executar análise
scan_sonar() {
    print_message $BLUE "🔍 Executando análise do código..."
    
    # Verificar se o SonarQube está rodando
    if ! curl -s "$SONAR_URL" > /dev/null; then
        print_message $RED "❌ SonarQube não está acessível em $SONAR_URL"
        print_message $YELLOW "💡 Execute: ./scripts/sonar.sh start"
        exit 1
    fi
    
    # Verificar se o token foi fornecido
    if [ -z "$SONAR_TOKEN" ]; then
        print_message $YELLOW "⚠️  Token do SonarQube não encontrado."
        print_message $BLUE "📝 Para obter o token:"
        print_message $BLUE "   1. Acesse $SONAR_URL"
        print_message $BLUE "   2. Faça login (admin/admin)"
        print_message $BLUE "   3. Vá em User > My Account > Security"
        print_message $BLUE "   4. Gere um novo token"
        print_message $BLUE "   5. Execute: export SONAR_TOKEN=seu_token_aqui"
        exit 1
    fi
    
    # Executar análise
    if command -v sonar-scanner &> /dev/null; then
        sonar-scanner \
            -Dsonar.projectKey="$PROJECT_KEY" \
            -Dsonar.sources=src/ \
            -Dsonar.host.url="$SONAR_URL" \
            -Dsonar.login="$SONAR_TOKEN"
    else
        print_message $YELLOW "⚠️  SonarScanner não encontrado. Usando Docker..."
        docker run --rm \
            -v "$(pwd)":/usr/src \
            -w /usr/src \
            sonarsource/sonar-scanner-cli \
            -Dsonar.projectKey="$PROJECT_KEY" \
            -Dsonar.sources=src/ \
            -Dsonar.host.url=http://host.docker.internal:9000 \
            -Dsonar.login="$SONAR_TOKEN"
    fi
    
    if [ $? -eq 0 ]; then
        print_message $GREEN "✅ Análise concluída com sucesso!"
        print_message $BLUE "🌐 Veja os resultados em: $SONAR_URL"
    else
        print_message $RED "❌ Erro durante a análise"
        exit 1
    fi
}

# Função para mostrar ajuda
show_help() {
    print_message $BLUE "🔧 Script de Gerenciamento do SonarQube"
    echo ""
    echo "Uso: $0 [comando]"
    echo ""
    echo "Comandos disponíveis:"
    echo "  start     - Inicia o SonarQube"
    echo "  stop      - Para o SonarQube"
    echo "  restart   - Reinicia o SonarQube"
    echo "  status    - Mostra o status dos containers"
    echo "  logs      - Mostra os logs do SonarQube"
    echo "  scan      - Executa análise do código"
    echo "  help      - Mostra esta ajuda"
    echo ""
    echo "Exemplos:"
    echo "  $0 start"
    echo "  $0 scan"
    echo "  export SONAR_TOKEN=abc123 && $0 scan"
}

# Main
case "${1:-help}" in
    start)
        start_sonar
        ;;
    stop)
        stop_sonar
        ;;
    restart)
        restart_sonar
        ;;
    status)
        status_sonar
        ;;
    logs)
        logs_sonar
        ;;
    scan)
        scan_sonar
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_message $RED "❌ Comando inválido: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
