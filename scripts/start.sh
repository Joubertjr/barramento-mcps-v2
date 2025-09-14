#!/bin/bash

echo "🚀 Iniciando Barramento de MCPs v2.0"
echo "======================================"

# Verificar se Docker está rodando
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker não está rodando. Por favor, inicie o Docker primeiro."
    exit 1
fi

# Verificar se Docker Compose está disponível
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose não encontrado. Por favor, instale o Docker Compose."
    exit 1
fi

echo "✅ Docker e Docker Compose verificados"

# Parar containers existentes
echo "🛑 Parando containers existentes..."
docker-compose down

# Construir e iniciar serviços
echo "🔨 Construindo e iniciando serviços..."
docker-compose up --build -d

# Aguardar serviços ficarem prontos
echo "⏳ Aguardando serviços ficarem prontos..."
sleep 30

# Verificar status dos serviços
echo "📊 Verificando status dos serviços..."
docker-compose ps

echo ""
echo "🎉 Barramento de MCPs v2.0 iniciado com sucesso!"
echo ""
echo "📋 Serviços disponíveis:"
echo "  • AgentOps Service:     http://localhost:8083"
echo "  • Workflow Service:     http://localhost:8080"
echo "  • Catalog Service:      http://localhost:8081"
echo "  • Governance Service:   http://localhost:8082"
echo "  • Routing Service:      http://localhost:8086"
echo "  • Testing Service:      http://localhost:8084"
echo "  • Deployment Service:   http://localhost:8085"
echo ""
echo "📊 Observabilidade:"
echo "  • Prometheus:           http://localhost:9090"
echo "  • Grafana:              http://localhost:3000 (admin/admin)"
echo "  • RabbitMQ Management:  http://localhost:15672 (admin/admin)"
echo ""
echo "🔧 Para parar os serviços: docker-compose down"
echo "📝 Para ver logs: docker-compose logs -f [service-name]"
