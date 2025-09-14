# GitHub Integration MCP Server v2.0 - Dockerfile

FROM python:3.11-slim

# Metadados
LABEL maintainer="MCP Barramento v2.0"
LABEL version="2.0.0"
LABEL description="GitHub Integration MCP Server"

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Criar usuário não-root
RUN groupadd -r mcp && useradd -r -g mcp mcp

# Criar diretórios
WORKDIR /app
RUN mkdir -p /app/logs /app/config /app/data && \
    chown -R mcp:mcp /app

# Copiar requirements e instalar dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código da aplicação
COPY . .

# Configurar permissões
RUN chown -R mcp:mcp /app && \
    chmod +x main.py

# Mudar para usuário não-root
USER mcp

# Expor porta
EXPOSE 8009

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8009/health || exit 1

# Comando de inicialização
CMD ["python", "main.py"]
