# 📚 PROTOCOLO À PROVA DE ERROS - DOWNLOAD DE LIVROS

## 🎯 **SITUAÇÃO**: Usuário pede para baixar X livros sobre [TÓPICO]

## ✅ **PROCESSO OBRIGATÓRIO (NUNCA PULAR ETAPAS)**

### **ETAPA 1: VERIFICAÇÃO PRÉVIA (OBRIGATÓRIA)**
```bash
# 1.1 Verificar se Docker está rodando
docker info > /dev/null 2>&1 && echo "✅ Docker OK" || echo "❌ Docker NÃO está rodando"

# 1.2 Verificar se o container Ocean PDF está ativo
docker ps | grep ocean-pdf-scraper || echo "❌ Container não encontrado"

# 1.3 Verificar se o serviço está respondendo
curl -s http://localhost:8094/health | jq .status || echo "❌ Serviço não responde"
```

### **ETAPA 2: INICIALIZAÇÃO (SE NECESSÁRIO)**
```bash
# 2.1 Se container não estiver rodando:
docker-compose up -d ocean-pdf-scraper-mcp

# 2.2 Aguardar inicialização
sleep 10

# 2.3 Verificar novamente
curl -s http://localhost:8094/health | jq .status
```

### **ETAPA 3: EXECUÇÃO DO DOWNLOAD (ESTRATÉGIA PROGRESSIVA)**

#### **3.1 ESTRATÉGIA DE BUSCA PROGRESSIVA COM VERIFICAÇÃO (OBRIGATÓRIA):**

**PASSO 1 - Busca Simples (SEMPRE PRIMEIRO):**
```bash
echo "🔍 BUSCA 1: [TÍTULO_PRINCIPAL]" && \
echo "========================================" && \
echo "" && \
echo "📚 Executando download com Ocean PDF Scraper..." && \
RESULTADO1=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "[TÍTULO_PRINCIPAL]", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 1: Verificando se o título encontrado corresponde..." && \
echo "$RESULTADO1" | jq -r '.results[0].title' && \
echo "✅ Se o título corresponde ao livro desejado, PARAR AQUI!" && \
echo "❌ Se NÃO corresponde, continuar para PASSO 2"
```

**PASSO 2 - Se falhar ou não corresponder, adicionar autor:**
```bash
echo "🔍 BUSCA 2: [TÍTULO] [AUTOR_PRINCIPAL]" && \
RESULTADO2=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "[TÍTULO] [AUTOR_PRINCIPAL]", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 2: Verificando título E autor..." && \
echo "$RESULTADO2" | jq -r '.results[0].title' && \
echo "✅ Se título E autor correspondem ao livro desejado, PARAR AQUI!" && \
echo "❌ Se NÃO corresponde, continuar para PASSO 3"
```

**PASSO 3 - Se ainda falhar, usar termo completo:**
```bash
echo "🔍 BUSCA 3: [TÍTULO] [AUTOR1] [AUTOR2]" && \
RESULTADO3=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "[TÍTULO] [AUTOR1] [AUTOR2]", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 3: Verificação final - título e todos os autores..." && \
echo "$RESULTADO3" | jq -r '.results[0].title' && \
echo "✅ Se corresponde completamente, SUCESSO!" && \
echo "❌ Se ainda não corresponde, livro pode não estar disponível"
```

### **ETAPA 4: VERIFICAÇÃO DOS RESULTADOS E RASTREABILIDADE**
```bash
# 4.1 Verificar arquivos baixados
ls -la _download/verificados/

# 4.2 Verificar rastreabilidade automática
curl -s http://localhost:8094/traceability/sessions | jq .

# 4.3 Verificar sessão específica (substituir SESSION_ID pelo ID retornado)
curl -s http://localhost:8094/traceability/session/SESSION_ID | jq .

# 4.4 Verificar logs do container
docker logs jjj_teste_server_mcp-ocean-pdf-scraper-mcp-1 --tail 10
```

### **ETAPA 5: RASTREABILIDADE AUTOMÁTICA**
O sistema agora cria automaticamente:
- ✅ **Diretório por pedido:** `_download/verificados/pedido_YYYYMMDD_HHMMSS/`
- ✅ **README.md completo:** Documentação detalhada do processo
- ✅ **session_data.json:** Dados estruturados da sessão
- ✅ **Organização de arquivos:** PDFs movidos para diretório específico
- ✅ **APIs de consulta:** Endpoints para acessar histórico

## 🚨 **ERROS QUE NUNCA MAIS DEVO COMETER**

### ❌ **PROIBIDO:**
- Executar `python main.py` localmente
- Usar porta `8000` em vez de `8094`
- Tentar instalar dependências manualmente
- Configurar variáveis de ambiente locais
- Criar PDFs simulados
- Ignorar Docker Compose
- **🚨 NOVO: Usar termos de busca muito específicos na primeira tentativa**
- **🚨 NOVO: Pular a estratégia de busca progressiva**

### ✅ **OBRIGATÓRIO:**
- Sempre usar Docker Compose
- Sempre usar porta `8094`
- Sempre verificar se Docker está rodando
- Sempre seguir este protocolo exato
- **🚨 NOVO: SEMPRE começar com o título principal do livro**
- **🚨 NOVO: SEMPRE usar estratégia de busca progressiva**
- **🚨 NOVO: SEMPRE tentar busca simples ANTES de busca complexa**
- **🚨 NOVO: SEMPRE verificar se o título encontrado corresponde ao livro desejado**
- **🚨 NOVO: SEMPRE verificar se os autores correspondem aos autores desejados**

## 📋 **CHECKLIST DE VALIDAÇÃO**

Antes de qualquer download, verificar:
- [ ] Docker está rodando?
- [ ] Container ocean-pdf-scraper está ativo?
- [ ] Serviço responde em localhost:8094?
- [ ] Pasta _download/ existe?
- [ ] **🚨 NOVO: Estou usando busca progressiva?**
- [ ] **🚨 NOVO: Comecei com o título principal?**
- [ ] **🚨 NOVO: Se falhar, tentei com autor?**
- [ ] **🚨 NOVO: Verifiquei se o título encontrado corresponde ao desejado?**
- [ ] **🚨 NOVO: Verifiquei se os autores correspondem aos desejados?**

## 🎯 **EXEMPLO PRÁTICO: "IdeaFlow - Jeremy Utley"**

```bash
# VERIFICAÇÃO
docker ps | grep ocean-pdf-scraper

# EXECUÇÃO COM ESTRATÉGIA PROGRESSIVA E VERIFICAÇÃO

# PASSO 1: Busca simples (SEMPRE PRIMEIRO!)
echo "🔍 BUSCA 1: IdeaFlow" && \
RESULTADO1=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "IdeaFlow", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 1: Título encontrado:" && \
echo "$RESULTADO1" | jq -r '.results[0].title' && \
echo "✅ Se corresponde a 'IdeaFlow: The Only Business Metric That Matters', PARAR AQUI!" && \
echo "❌ Se NÃO corresponde, continuar para PASSO 2"

# PASSO 2: Se não corresponder, adicionar autor
echo "🔍 BUSCA 2: IdeaFlow Jeremy Utley" && \
RESULTADO2=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "IdeaFlow Jeremy Utley", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 2: Título e autor encontrados:" && \
echo "$RESULTADO2" | jq -r '.results[0].title' && \
echo "✅ Se corresponde a 'IdeaFlow' E contém 'Jeremy Utley', PARAR AQUI!" && \
echo "❌ Se NÃO corresponde, continuar para PASSO 3"

# PASSO 3: Se ainda não corresponder, termo completo
echo "🔍 BUSCA 3: IdeaFlow Jeremy Utley Perry Klebahn" && \
RESULTADO3=$(curl -X POST "http://localhost:8094/workflow/ocean_pdf" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "IdeaFlow Jeremy Utley Perry Klebahn", "max_downloads": 1, "max_pages": 3, "timeout": 45}' \
  --max-time 120) && \
echo "🔍 VERIFICAÇÃO 3: Verificação final:" && \
echo "$RESULTADO3" | jq -r '.results[0].title' && \
echo "✅ Se corresponde completamente, SUCESSO!" && \
echo "❌ Se ainda não corresponde, livro pode não estar disponível"

# VERIFICAÇÃO FINAL
ls -la _download/verificados/
```

## 🔍 **CRITÉRIOS DE VERIFICAÇÃO DE CORRESPONDÊNCIA**

### **✅ TÍTULO CORRESPONDE SE:**
- Contém a palavra-chave principal (ex: "IdeaFlow")
- É similar ao título desejado (variações aceitáveis)
- Não é um livro completamente diferente

### **✅ AUTOR CORRESPONDE SE:**
- Contém o nome do autor principal
- Pode ter variações no nome (ex: "Jeremy Utley" vs "Jeremy C. Utley")
- Co-autores podem estar presentes ou ausentes

### **❌ NÃO CORRESPONDE SE:**
- Título completamente diferente
- Autor completamente diferente
- Apenas palavra-chave em comum (ex: buscar "Python" e encontrar "Python for Kids" quando queria "Python for Data Science")

## 🔒 **REGRA DE OURO**

**SE ALGUÉM PEDIR LIVROS:**
1. ✅ Verificar Docker primeiro
2. ✅ Usar porta 8094
3. ✅ **🚨 NOVO: SEMPRE começar com título principal**
4. ✅ **🚨 NOVO: Usar estratégia de busca progressiva**
5. ✅ **🚨 NOVO: SEMPRE verificar correspondência antes de baixar**
6. ✅ Verificar resultados
7. ✅ **🚨 NOVO: Sistema de rastreabilidade automática ativado**
8. ✅ **🚨 NOVO: Consultar APIs de rastreabilidade se necessário**

**NUNCA:**
- ❌ Executar localmente
- ❌ Criar arquivos simulados
- ❌ Ignorar Docker
- ❌ Usar outras portas
- ❌ **🚨 NOVO: Usar termos muito específicos na primeira tentativa**
- ❌ **🚨 NOVO: Pular a busca progressiva**
- ❌ **🚨 NOVO: Baixar sem verificar se corresponde ao livro desejado**

---

**📅 Criado**: 14 de Setembro de 2024  
**🎯 Status**: Protocolo Obrigatório ✅  
**🔄 Para**: Todos os futuros downloads de livros
