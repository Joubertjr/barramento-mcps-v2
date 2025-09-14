#!/usr/bin/env python3
"""
Versão SUPER SIMPLES usando Crawl4AI
Aproveitando ao máximo as funcionalidades nativas
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
import re

async def download_ocean_pdf(keyword="data science", download_dir="./downloads"):
    """
    Função ultra-simples para baixar PDF do Ocean of PDF
    Usa apenas Crawl4AI + aiohttp
    """
    
    # Criar diretório de download
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🔍 Buscando '{keyword}' no Ocean of PDF...")
    
    # Configuração do navegador
    browser_config = BrowserConfig(
        headless=True,
        verbose=True,
        # Usar navegador indetectável se disponível
        browser_type="undetected"  # Opcional: para evitar detecção
    )
    
    # URL de busca
    search_url = f"https://oceanofpdf.com/?s={keyword.replace(' ', '+')}"
    
    # Configuração de execução
    run_config = CrawlerRunConfig(
        cache_mode="bypass",
        # Aguardar carregamento completo
        wait_for="networkidle",
        # Executar JavaScript para revelar links
        js_code=[
            "window.scrollTo(0, document.body.scrollHeight);",
            "await new Promise(r => setTimeout(r, 2000));",
            "document.querySelectorAll('button, .btn, [onclick]').forEach(btn => {",
            "  const text = btn.textContent.toLowerCase();",
            "  if (text.includes('download') || text.includes('pdf') || text.includes('get')) {",
            "    btn.click();",
            "  }",
            "});",
            "await new Promise(r => setTimeout(r, 1000));",
            "window.scrollTo(0, document.body.scrollHeight);",
            "await new Promise(r => setTimeout(r, 1000));"
        ]
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        # 1. Fazer a busca
        result = await crawler.arun(search_url, config=run_config)
        
        if not result.success:
            print("❌ Erro ao acessar a página de busca")
            return None
        
        print("✅ Página de busca carregada")
        
        # 2. Extrair links usando BeautifulSoup (já incluído no CrawlResult)
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(result.html, 'html.parser')
        
        # Encontrar links de livros
        book_links = []
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            text = link.get_text().strip()
            
            # Filtrar links de livros (não são PDFs diretos)
            if (href and 
                'oceanofpdf.com' in href and 
                '/?s=' not in href and 
                '#' not in href and
                text and
                len(text) > 10):  # Títulos de livros são geralmente longos
                book_links.append((href, text))
        
        if not book_links:
            print("❌ Nenhum livro encontrado")
            return None
        
        print(f"📚 Encontrados {len(book_links)} livros")
        
        # 3. Pegar o primeiro livro
        first_book_url, first_book_title = book_links[0]
        print(f"📖 Acessando: {first_book_title}")
        print(f"🔗 URL: {first_book_url}")
        
        # 4. Acessar a página do livro
        book_result = await crawler.arun(first_book_url, config=run_config)
        
        if not book_result.success:
            print("❌ Erro ao acessar página do livro")
            return None
        
        # 5. Encontrar link do PDF
        book_soup = BeautifulSoup(book_result.html, 'html.parser')
        pdf_links = []
        
        for link in book_soup.find_all('a', href=True):
            href = link.get('href')
            text = link.get_text().strip().lower()
            
            # Procurar por links de PDF
            if (href and 
                ('pdf' in href.lower() or 
                 'download' in text or 
                 'pdf' in text or
                 href.endswith('.pdf'))):
                pdf_links.append(href)
        
        if not pdf_links:
            print("❌ Nenhum link de PDF encontrado")
            return None
        
        # 6. Pegar o primeiro link de PDF válido
        pdf_url = pdf_links[0]
        
        # Converter para URL absoluta se necessário
        if pdf_url.startswith('/'):
            pdf_url = f"https://oceanofpdf.com{pdf_url}"
        elif not pdf_url.startswith('http'):
            pdf_url = f"https://oceanofpdf.com/{pdf_url}"
        
        print(f"📄 Link do PDF: {pdf_url}")
        
        # 7. Baixar o PDF
        filename = re.sub(r'[<>:"/\\|?*]', '', first_book_title)
        filename = re.sub(r'\s+', '_', filename.strip())
        if len(filename) > 100:
            filename = filename[:100]
        filename += ".pdf"
        
        filepath = download_path / filename
        
        print(f"⬇️ Baixando: {filename}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(pdf_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(filepath, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                await f.write(chunk)
                        
                        print(f"✅ Download concluído: {filepath}")
                        return filepath
                    else:
                        print(f"❌ Erro HTTP: {response.status}")
                        return None
        except Exception as e:
            print(f"❌ Erro no download: {str(e)}")
            return None

# Versão ainda mais simples - uma linha!
async def quick_download(keyword):
    """Versão de uma linha usando Crawl4AI"""
    return await download_ocean_pdf(keyword)

async def main():
    """
    Exemplo de uso
    """
    print("🚀 Iniciando download automático do Ocean of PDF...")
    
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
