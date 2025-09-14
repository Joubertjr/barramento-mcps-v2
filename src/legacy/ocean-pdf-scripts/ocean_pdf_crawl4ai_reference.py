#!/usr/bin/env python3
"""
Solução usando funcionalidades nativas do Crawl4AI
Muito mais simples e eficiente!
"""

import asyncio
import os
import re
from pathlib import Path
from urllib.parse import urljoin
import aiohttp
import aiofiles
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy
import json

class OceanPDFCrawl4AI:
    def __init__(self, download_dir="./downloads"):
        self.base_url = "https://oceanofpdf.com"
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
    
    async def search_and_download(self, keyword, book_index=0):
        """
        Fluxo completo usando Crawl4AI - muito mais simples!
        """
        print(f"🔍 Buscando: '{keyword}'")
        
        # 1. BUSCA usando Crawl4AI
        search_url = f"{self.base_url}/?s={keyword.replace(' ', '+')}"
        
        browser_config = BrowserConfig(
            headless=True,
            verbose=True
        )
        
        # Schema para extrair links dos livros
        search_schema = {
            "name": "Search Results",
            "baseSelector": "article",
            "fields": [
                {
                    "name": "title",
                    "selector": "h2 a, h3 a",
                    "type": "text"
                },
                {
                    "name": "link",
                    "selector": "h2 a, h3 a",
                    "type": "attribute",
                    "attribute": "href"
                }
            ]
        }
        
        search_strategy = JsonCssExtractionStrategy(search_schema)
        
        run_config = CrawlerRunConfig(
            extraction_strategy=search_strategy,
            cache_mode="bypass"
        )
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            # Buscar livros
            result = await crawler.arun(search_url, config=run_config)
            
            if not result.extracted_content:
                print("❌ Nenhum resultado encontrado")
                return None
            
            books = json.loads(result.extracted_content)
            if not books:
                print("❌ Nenhum livro encontrado")
                return None
            
            # Selecionar livro
            if book_index >= len(books):
                book_index = 0
            
            selected_book = books[book_index]
            book_title = selected_book.get('title', 'Unknown')
            book_url = selected_book.get('link', '')
            
            print(f"📚 Livro selecionado: {book_title}")
            print(f"🔗 URL: {book_url}")
            
            # 2. EXTRAIR LINK DO PDF usando Crawl4AI
            pdf_schema = {
                "name": "PDF Links",
                "baseSelector": "body",
                "fields": [
                    {
                        "name": "pdf_link",
                        "selector": "a[href*='.pdf'], a[href*='download']",
                        "type": "attribute",
                        "attribute": "href"
                    }
                ]
            }
            
            pdf_strategy = JsonCssExtractionStrategy(pdf_schema)
            
            pdf_config = CrawlerRunConfig(
                extraction_strategy=pdf_strategy,
                cache_mode="bypass",
                # Aguardar carregamento completo
                wait_for="networkidle",
                # Executar JavaScript para revelar links
                js_code=[
                    "window.scrollTo(0, document.body.scrollHeight);",
                    "await new Promise(r => setTimeout(r, 2000));"
                ]
            )
            
            # Extrair link do PDF
            pdf_result = await crawler.arun(book_url, config=pdf_config)
            
            if not pdf_result.extracted_content:
                print("❌ Link de PDF não encontrado")
                return None
            
            pdf_data = json.loads(pdf_result.extracted_content)
            pdf_links = pdf_data.get('pdf_link', [])
            
            if not pdf_links:
                print("❌ Nenhum link de PDF encontrado")
                return None
            
            # Pegar o primeiro link válido
            pdf_url = None
            for link in pdf_links:
                if link and ('pdf' in link.lower() or 'download' in link.lower()):
                    pdf_url = link
                    break
            
            if not pdf_url:
                print("❌ Link de PDF inválido")
                return None
            
            # Converter para URL absoluta
            if pdf_url.startswith('/'):
                pdf_url = urljoin(self.base_url, pdf_url)
            elif not pdf_url.startswith('http'):
                pdf_url = urljoin(book_url, pdf_url)
            
            print(f"📄 Link do PDF: {pdf_url}")
            
            # 3. BAIXAR o PDF
            filename = self.sanitize_filename(book_title)
            return await self.download_pdf(pdf_url, filename)
    
    async def download_pdf(self, pdf_url, filename):
        """
        Baixar PDF usando aiohttp
        """
        print(f"⬇️ Baixando: {filename}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(pdf_url) as response:
                    if response.status == 200:
                        filepath = self.download_dir / filename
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
    
    def sanitize_filename(self, title):
        """
        Limpar nome do arquivo
        """
        filename = re.sub(r'[<>:"/\\|?*]', '', title)
        filename = re.sub(r'\s+', '_', filename.strip())
        if len(filename) > 100:
            filename = filename[:100]
        return f"{filename}.pdf"

# Versão ainda mais simples usando apenas Crawl4AI
async def simple_ocean_pdf_download(keyword, download_dir="./downloads"):
    """
    Versão ultra-simples usando apenas Crawl4AI
    """
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🚀 Buscando '{keyword}' no Ocean of PDF...")
    
    browser_config = BrowserConfig(headless=True, verbose=True)
    
    # Configuração para extrair tudo de uma vez
    schema = {
        "name": "Ocean PDF Data",
        "baseSelector": "body",
        "fields": [
            {
                "name": "book_links",
                "selector": "article h2 a, article h3 a",
                "type": "attribute",
                "attribute": "href"
            },
            {
                "name": "book_titles",
                "selector": "article h2 a, article h3 a",
                "type": "text"
            },
            {
                "name": "pdf_links",
                "selector": "a[href*='.pdf'], a[href*='download']",
                "type": "attribute", 
                "attribute": "href"
            }
        ]
    }
    
    extraction_strategy = JsonCssExtractionStrategy(schema)
    
    run_config = CrawlerRunConfig(
        extraction_strategy=extraction_strategy,
        cache_mode="bypass",
        wait_for="networkidle",
        # JavaScript para scroll e revelar links
        js_code=[
            "window.scrollTo(0, document.body.scrollHeight);",
            "await new Promise(r => setTimeout(r, 3000));",
            "// Clicar em elementos que podem revelar downloads",
            "document.querySelectorAll('button, .btn').forEach(btn => {",
            "  if (btn.textContent.toLowerCase().includes('download')) {",
            "    btn.click();",
            "  }",
            "});",
            "await new Promise(r => setTimeout(r, 2000));"
        ]
    )
    
    search_url = f"https://oceanofpdf.com/?s={keyword.replace(' ', '+')}"
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(search_url, config=run_config)
        
        if result.extracted_content:
            data = json.loads(result.extracted_content)
            book_links = data.get('book_links', [])
            book_titles = data.get('book_titles', [])
            pdf_links = data.get('pdf_links', [])
            
            print(f"📚 Encontrados {len(book_links)} livros")
            print(f"📄 Encontrados {len(pdf_links)} links de PDF")
            
            # Pegar o primeiro livro e primeiro PDF
            if book_links and pdf_links:
                book_title = book_titles[0] if book_titles else "Unknown_Book"
                pdf_url = pdf_links[0]
                
                # Converter URL
                if pdf_url.startswith('/'):
                    pdf_url = f"https://oceanofpdf.com{pdf_url}"
                
                # Baixar
                filename = re.sub(r'[<>:"/\\|?*]', '', book_title)
                filename = re.sub(r'\s+', '_', filename.strip()) + ".pdf"
                filepath = download_path / filename
                
                print(f"⬇️ Baixando: {filename}")
                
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
            else:
                print("❌ Nenhum livro ou PDF encontrado")
                return None
        else:
            print("❌ Erro na extração")
            return None

async def main():
    """
    Exemplo de uso - escolha uma das versões
    """
    
    # OPÇÃO 1: Versão com classe (mais controle)
    print("=== OPÇÃO 1: Versão com Classe ===")
    downloader = OceanPDFCrawl4AI()
    result1 = await downloader.search_and_download("data science", book_index=0)
    
    print("\n" + "="*50 + "\n")
    
    # OPÇÃO 2: Versão ultra-simples (uma função só)
    print("=== OPÇÃO 2: Versão Ultra-Simples ===")
    result2 = await simple_ocean_pdf_download("data science")
    
    if result1 or result2:
        print("🎉 Pelo menos um download foi bem-sucedido!")
    else:
        print("❌ Nenhum download foi bem-sucedido")

if __name__ == "__main__":
    asyncio.run(main())
