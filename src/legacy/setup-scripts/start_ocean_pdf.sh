#!/bin/bash

echo "🚀 Iniciando Barramento de MCPs - Foco no Fluxo Ocean PDF"
echo "========================================================="

# Verificar se Docker está rodando
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker não está rodando. Por favor, inicie o Docker primeiro."
    exit 1
fi

echo "✅ Docker está rodando"

# Parar containers existentes (se houver)
echo "🛑 Parando containers existentes..."
docker-compose down

# Construir e iniciar apenas os serviços essenciais para Ocean PDF
echo "🔨 Construindo e iniciando serviços essenciais..."

# Iniciar serviços base
echo "📦 Iniciando serviços base (PostgreSQL, RabbitMQ)..."
docker-compose up -d postgres rabbitmq

# Aguardar serviços base ficarem prontos
echo "⏳ Aguardando serviços base..."
sleep 10

# Iniciar Ocean PDF Scraper MCP
echo "🌊 Iniciando Ocean PDF Scraper MCP..."
docker-compose up -d ocean-pdf-scraper-mcp

# Aguardar MCP ficar pronto
echo "⏳ Aguardando Ocean PDF Scraper..."
sleep 15

# Iniciar Workflow Service
echo "⚙️ Iniciando Workflow Service..."
docker-compose up -d workflow-service

# Aguardar Workflow Service ficar pronto
echo "⏳ Aguardando Workflow Service..."
sleep 10

# Iniciar AgentOps Service (para observabilidade)
echo "📊 Iniciando AgentOps Service..."
docker-compose up -d agentops-service

# Aguardar AgentOps ficar pronto
echo "⏳ Aguardando AgentOps Service..."
sleep 5

echo ""
echo "🎉 Serviços iniciados com sucesso!"
echo ""
echo "📋 Serviços disponíveis:"
echo "   - Ocean PDF Scraper MCP: http://localhost:8094"
echo "   - Workflow Service: http://localhost:8080"
echo "   - AgentOps Service: http://localhost:8083"
echo ""
echo "🧪 Para testar o fluxo, execute:"
echo "   python test_ocean_pdf_flow.py"
echo ""
echo "📊 Para ver métricas e ROI:"
echo "   curl http://localhost:8094/metrics"
echo ""
echo "🔍 Para ver workflows disponíveis:"
echo "   curl http://localhost:8080/workflows"
echo ""

# Verificar se todos os serviços estão saudáveis
echo "🏥 Verificando saúde dos serviços..."

# Verificar Ocean PDF Scraper
if curl -s http://localhost:8094/health > /dev/null; then
    echo "✅ Ocean PDF Scraper: Saudável"
else
    echo "❌ Ocean PDF Scraper: Não está respondendo"
fi

# Verificar Workflow Service
if curl -s http://localhost:8080/health > /dev/null; then
    echo "✅ Workflow Service: Saudável"
else
    echo "❌ Workflow Service: Não está respondendo"
fi

# Verificar AgentOps Service
if curl -s http://localhost:8083/health > /dev/null; then
    echo "✅ AgentOps Service: Saudável"
else
    echo "❌ AgentOps Service: Não está respondendo"
fi

echo ""
echo "🎯 Pronto para testar o fluxo Ocean PDF!"
echo "   Execute: python test_ocean_pdf_flow.py"
