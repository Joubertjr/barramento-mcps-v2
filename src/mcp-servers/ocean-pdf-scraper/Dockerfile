FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    gnupg \
    gpg \
    build-essential \
    gcc \
    g++ \
    make \
    unzip \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependências para ChromeDriver
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Configurar ambiente para Selenium
ENV DISPLAY=:99

# Copiar código da aplicação
COPY . .

# Criar diretório para downloads
RUN mkdir -p /tmp
RUN mkdir -p /app/_download

# Expor porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando para executar a aplicação
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
