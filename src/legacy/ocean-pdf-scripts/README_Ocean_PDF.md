# 🌊 Automação Ocean of PDF com Crawl4AI

Este projeto demonstra como automatizar o download de PDFs do site Ocean of PDF usando diferentes abordagens com Crawl4AI.

## 🎯 O que faz

1. **Busca** por palavra-chave no Ocean of PDF
2. **Clica** no primeiro resultado
3. **Encontra** o link de download do PDF
4. **Baixa** o arquivo automaticamente

## 📁 Arquivos Disponíveis

### 1. `ocean_pdf_simple.py` ⭐ **RECOMENDADO**
**Versão mais simples e eficiente**
- Usa apenas Crawl4AI + aiohttp
- Aproveita funcionalidades nativas do Crawl4AI
- Código limpo e fácil de entender
- **Melhor para iniciantes**

```python
from ocean_pdf_simple import download_ocean_pdf

# Uso simples
result = await download_ocean_pdf("data science")
```

### 2. `ocean_pdf_crawl4ai.py`
**Versão com mais controle**
- Usa estratégias de extração do Crawl4AI
- Mais opções de configuração
- Tratamento de erros robusto
- **Bom para casos complexos**

### 3. `ocean_pdf_docker.py`
**Versão usando Docker**
- Usa Crawl4AI como serviço Docker
- Ideal para produção
- Escalável e isolado
- **Bom para ambientes de produção**

### 4. `ocean_pdf_advanced.py`
**Versão com recursos avançados**
- Múltiplas estratégias de busca
- Retry automático
- Tratamento de erros completo
- **Bom para casos críticos**

## 🚀 Como Usar

### Instalação
```bash
# Instalar Crawl4AI
pip install crawl4ai

# Instalar dependências adicionais
pip install aiohttp aiofiles beautifulsoup4

# Configurar navegador
crawl4ai-setup
```

### Uso Básico
```python
import asyncio
from ocean_pdf_simple import download_ocean_pdf

async def main():
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf("data science")
    
    if result:
        print(f"✅ Download concluído: {result}")
    else:
        print("❌ Falha no download")

asyncio.run(main())
```

### Uso com Docker
```bash
# 1. Iniciar Crawl4AI Docker
docker run -d -p 11235:11235 --name crawl4ai --shm-size=1g unclecode/crawl4ai:latest

# 2. Executar script
python ocean_pdf_docker.py
```

## 🔧 Configurações

### Palavras-chave suportadas
- "data science"
- "machine learning"
- "python programming"
- "artificial intelligence"
- Qualquer termo de busca

### Diretório de download
Por padrão, os arquivos são salvos em `./downloads/`. Você pode alterar:

```python
result = await download_ocean_pdf("data science", download_dir="/caminho/personalizado")
```

## 🛡️ Recursos de Segurança

### Navegador Indetectável
```python
browser_config = BrowserConfig(
    browser_type="undetected",  # Evita detecção de bot
    headless=True
)
```

### User-Agent Personalizado
```python
browser_config = BrowserConfig(
    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
)
```

## 🐛 Solução de Problemas

### Erro: "Nenhum livro encontrado"
- Verifique se a palavra-chave está correta
- Tente palavras-chave mais específicas
- O site pode ter mudado sua estrutura

### Erro: "Link de PDF não encontrado"
- O site pode usar JavaScript para revelar links
- Tente aumentar o tempo de espera
- Verifique se o site não mudou

### Erro de Download
- Verifique sua conexão com a internet
- O link pode estar quebrado
- Tente novamente em alguns minutos

## 📊 Comparação das Abordagens

| Característica | Simple | Crawl4AI | Docker | Advanced |
|----------------|--------|----------|--------|----------|
| **Facilidade** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| **Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Controle** | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Robustez** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Manutenção** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |

## 🎯 Recomendações

### Para Iniciantes
Use `ocean_pdf_simple.py` - é a versão mais fácil de entender e modificar.

### Para Produção
Use `ocean_pdf_docker.py` - oferece melhor isolamento e escalabilidade.

### Para Casos Complexos
Use `ocean_pdf_advanced.py` - tem mais recursos e tratamento de erros.

## ⚖️ Considerações Legais

⚠️ **IMPORTANTE**: Este script é apenas para fins educacionais. Certifique-se de:

1. Respeitar os termos de uso do site
2. Não sobrecarregar o servidor com muitas requisições
3. Usar apenas para conteúdo que você tem direito de acessar
4. Considerar as leis de direitos autorais do seu país

## 🤝 Contribuições

Sinta-se à vontade para:
- Reportar bugs
- Sugerir melhorias
- Adicionar novos recursos
- Otimizar o código

## 📝 Licença

Este projeto segue a mesma licença do Crawl4AI (Apache 2.0).
