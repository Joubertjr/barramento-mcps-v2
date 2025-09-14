# 📊 API de Rastreabilidade - Ocean PDF Scraper

## 🎯 **Visão Geral**

O sistema de rastreabilidade automatiza a documentação completa de cada pedido de download, criando um histórico detalhado e organizado de todas as operações.

## 🔧 **Funcionalidades Implementadas**

### **✅ Rastreabilidade Automática:**
- Criação automática de diretório por pedido
- Documentação completa em README.md
- Dados estruturados em JSON
- Organização automática de arquivos
- APIs para consulta do histórico

### **✅ Estrutura de Diretórios:**
```
_download/verificados/
├── pedido_20250914_160527/
│   ├── README.md                    # Documentação completa
│   ├── session_data.json           # Dados estruturados
│   ├── livro1.pdf                  # Arquivos baixados
│   ├── livro2.pdf
│   └── ...
├── pedido_20250914_161234/
│   └── ...
```

## 📚 **APIs Disponíveis**

### **1. Listar Todas as Sessões**
```bash
curl -s http://localhost:8094/traceability/sessions | jq .
```

**Response:**
```json
{
  "total_sessions": 5,
  "sessions": [
    {
      "session_id": "pedido_20250914_160527",
      "path": "/app/_download/verificados/pedido_20250914_160527",
      "created_at": "2024-09-14T16:05:27.123456",
      "readme_exists": true,
      "json_exists": true
    }
  ]
}
```

### **2. Obter Sessão Específica**
```bash
curl -s http://localhost:8094/traceability/session/pedido_20250914_160527 | jq .
```

**Response:**
```json
{
  "session_id": "pedido_20250914_160527",
  "session_dir": "/app/_download/verificados/pedido_20250914_160527",
  "session_data": {
    "request_info": {
      "keyword": "IdeaFlow",
      "max_results": 1,
      "timestamp": "2024-09-14T16:05:27"
    },
    "execution_steps": [...],
    "results": {
      "total_requested": 1,
      "successful_downloads": 1,
      "failed_downloads": 0,
      "total_size_mb": 3.37,
      "files_downloaded": [...]
    },
    "lessons_learned": [...],
    "commands_executed": [...]
  },
  "readme_content": "# 📚 RASTREABILIDADE DE DOWNLOAD...",
  "files": [
    {
      "name": "Ideaflow_The_Only_Business_Metric_That_Matters_-_Jeremy_Utley.pdf",
      "size_mb": 3.37,
      "modified_at": "2024-09-14T16:05:45.123456"
    }
  ],
  "total_files": 2
}
```

## 📋 **Estrutura de Dados**

### **session_data.json:**
```json
{
  "request_info": {
    "keyword": "string",
    "max_results": "number",
    "max_pages": "number",
    "max_books": "number",
    "timestamp": "ISO string"
  },
  "execution_steps": [
    {
      "timestamp": "ISO string",
      "type": "string",
      "description": "string",
      "details": {}
    }
  ],
  "results": {
    "total_requested": "number",
    "successful_downloads": "number",
    "failed_downloads": "number",
    "total_size_mb": "number",
    "execution_time_seconds": "number",
    "files_downloaded": [
      {
        "title": "string",
        "filename": "string",
        "size_mb": "number",
        "download_time": "number"
      }
    ]
  },
  "lessons_learned": [
    {
      "timestamp": "ISO string",
      "category": "string",
      "lesson": "string"
    }
  ],
  "commands_executed": [
    {
      "timestamp": "ISO string",
      "command": "string",
      "result": "string"
    }
  ],
  "start_time": "ISO string",
  "end_time": "ISO string"
}
```

## 🔍 **README.md Gerado Automaticamente**

Cada sessão recebe um README.md completo com:

- **📋 O que foi solicitado**
- **🔧 O que foi executado** (todas as etapas)
- **📊 Resultados obtidos** (estatísticas detalhadas)
- **🔍 Lições aprendidas** (erros e melhorias)
- **📋 Comandos executados** (histórico completo)
- **🎯 Status final** (sucesso/falha)

## 🚀 **Integração com Workflow Principal**

### **Resposta do Endpoint `/workflow/ocean_pdf`:**
```json
{
  "success": true,
  "workflow": "ocean_pdf_extraction",
  "keyword": "IdeaFlow",
  "session_id": "pedido_20250914_160527",
  "total_found": 1,
  "successful_downloads": 1,
  "success_rate": "100.0%",
  "traceability": {
    "session_id": "pedido_20250914_160527",
    "session_dir": "/app/_download/verificados/pedido_20250914_160527",
    "total_requested": 1,
    "successful_downloads": 1,
    "failed_downloads": 0,
    "success_rate": 100.0,
    "total_size_mb": 3.37,
    "files_count": 1
  },
  "results": [...]
}
```

## 📊 **Benefícios da Rastreabilidade**

### **✅ Para o Usuário:**
- Histórico completo de todos os pedidos
- Documentação automática de cada processo
- Organização automática de arquivos
- Facilidade para encontrar downloads anteriores

### **✅ Para o Sistema:**
- Auditoria completa de operações
- Identificação de padrões de erro
- Métricas de performance históricas
- Base para melhorias futuras

### **✅ Para Desenvolvimento:**
- Debugging facilitado
- Análise de performance
- Identificação de gargalos
- Documentação automática de bugs

## 🔧 **Configuração**

### **Variáveis de Ambiente:**
```bash
DOWNLOAD_DIR="/app/_download"           # Diretório base de downloads
VERIFIED_DIR="/app/_download/verificados"  # Diretório de arquivos verificados
```

### **Estrutura de Permissões:**
```bash
# O sistema precisa de permissões para:
# - Criar diretórios
# - Mover arquivos
# - Escrever README.md e JSON
# - Ler dados de sessões
```

## 📈 **Métricas Disponíveis**

### **Por Sessão:**
- Tempo total de execução
- Taxa de sucesso/falha
- Tamanho total dos arquivos
- Número de comandos executados
- Lições aprendidas identificadas

### **Histórico Geral:**
- Total de sessões realizadas
- Evolução da taxa de sucesso
- Padrões de erro mais comuns
- Performance ao longo do tempo

## 🎯 **Próximas Melhorias**

- [ ] Dashboard web para visualização
- [ ] Exportação de relatórios
- [ ] Alertas automáticos para falhas
- [ ] Integração com sistema de monitoramento
- [ ] Backup automático de sessões antigas

---

**📅 Implementado:** 14 de Setembro de 2024  
**🤖 Sistema:** Ocean PDF Scraper MCP Server v2.0  
**📁 Localização:** `src/mcp-servers/ocean-pdf-scraper/traceability.py`
