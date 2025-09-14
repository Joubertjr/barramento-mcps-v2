#!/usr/bin/env python3
"""
Versão ROBUSTA do Ocean PDF Downloader
Com timeouts maiores e tratamento de erros
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
import re

async def download_ocean_pdf(keyword="data science", download_dir="./downloads"):
    """
    Função para baixar PDF do Ocean of PDF - VERSÃO ROBUSTA
    """
    
    # Criar diretório de download
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🔍 Buscando '{keyword}' no Ocean of PDF...")
    
    # Configuração do navegador com timeout maior
    browser_config = BrowserConfig(
        headless=True,
        verbose=True,
        page_timeout=120000,  # 2 minutos
        navigation_timeout=120000
    )
    
    # URL de busca
    search_url = f"https://oceanofpdf.com/?s={keyword.replace(' ', '+')}"
    
    # Configuração de execução ROBUSTA
    run_config = CrawlerRunConfig(
        cache_mode="bypass",
        wait_for="domcontentloaded",  # Mais rápido que networkidle
        wait_for_timeout=30000,  # 30 segundos
        page_timeout=120000,  # 2 minutos
        # JavaScript simples
        js_code=[
            "window.scrollTo(0, document.body.scrollHeight);",
            "await new Promise(r => setTimeout(r, 2000));"
        ]
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        try:
            # 1. Fazer a busca
            print("📡 Acessando página de busca...")
            result = await crawler.arun(search_url, config=run_config)
            
            if not result.success:
                print("❌ Erro ao acessar a página de busca")
                print("🔄 Tentando sem JavaScript...")
                
                # Tentar sem JavaScript
                simple_config = CrawlerRunConfig(
                    cache_mode="bypass",
                    wait_for="domcontentloaded",
                    wait_for_timeout=15000
                )
                result = await crawler.arun(search_url, config=simple_config)
                
                if not result.success:
                    print("❌ Falha mesmo sem JavaScript")
                    return None
            
            print("✅ Página de busca carregada")
            
            # 2. Extrair links usando BeautifulSoup
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(result.html, 'html.parser')
            
            # Encontrar links de livros
            book_links = []
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text().strip()
                
                # Filtrar links de livros
                if (href and 
                    'oceanofpdf.com' in href and 
                    '/?s=' not in href and 
                    '#' not in href and
                    text and
                    len(text) > 10):
                    book_links.append((href, text))
            
            if not book_links:
                print("❌ Nenhum livro encontrado")
                print("🔍 Tentando busca alternativa...")
                
                # Busca alternativa - qualquer link que não seja de busca
                for link in soup.find_all('a', href=True):
                    href = link.get('href')
                    text = link.get_text().strip()
                    
                    if (href and 
                        'oceanofpdf.com' in href and 
                        '/?s=' not in href and 
                        text and
                        len(text) > 5):
                        book_links.append((href, text))
                
                if not book_links:
                    print("❌ Nenhum resultado encontrado")
                    return None
            
            print(f"📚 Encontrados {len(book_links)} livros")
            
            # 3. Pegar o primeiro livro
            first_book_url, first_book_title = book_links[0]
            print(f"📖 Acessando: {first_book_title}")
            print(f"🔗 URL: {first_book_url}")
            
            # 4. Acessar a página do livro
            print("📡 Acessando página do livro...")
            book_result = await crawler.arun(first_book_url, config=run_config)
            
            if not book_result.success:
                print("❌ Erro ao acessar página do livro")
                return None
            
            print("✅ Página do livro carregada")
            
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
                print("🔍 Tentando encontrar links alternativos...")
                
                # Buscar por qualquer link que possa ser de download
                for link in book_soup.find_all('a', href=True):
                    href = link.get('href')
                    if href and ('download' in href.lower() or 'get' in href.lower()):
                        pdf_links.append(href)
            
            if not pdf_links:
                print("❌ Nenhum link de download encontrado")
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
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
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
                
        except Exception as e:
            print(f"❌ Erro geral: {str(e)}")
            return None

async def main():
    """
    Exemplo de uso
    """
    print("🌊 Ocean PDF Downloader - Versão Robusta")
    print("=" * 50)
    
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
        print(f"📁 Tamanho: {result.stat().st_size / 1024 / 1024:.2f} MB")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
