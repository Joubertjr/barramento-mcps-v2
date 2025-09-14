#!/usr/bin/env python3
"""
Automação para download de PDFs do Ocean of PDF
Autor: Assistente AI
Data: 2024
"""

import asyncio
import os
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse
import aiohttp
import aiofiles
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy
import json
import time

class OceanPDFDownloader:
    def __init__(self, download_dir="./downloads"):
        self.base_url = "https://oceanofpdf.com"
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        
    async def search_books(self, keyword):
        """
        Busca livros por palavra-chave no Ocean of PDF
        """
        print(f"🔍 Buscando livros com a palavra-chave: '{keyword}'")
        
        # URL de busca
        search_url = f"{self.base_url}/?s={keyword.replace(' ', '+')}"
        
        browser_config = BrowserConfig(
            headless=True,
            verbose=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        # Estratégia de extração para capturar links dos livros
        schema = {
            "name": "Search Results",
            "baseSelector": "article",
            "fields": [
                {
                    "name": "title",
                    "selector": "h2 a, h3 a, .entry-title a",
                    "type": "text"
                },
                {
                    "name": "link",
                    "selector": "h2 a, h3 a, .entry-title a",
                    "type": "attribute",
                    "attribute": "href"
                },
                {
                    "name": "description",
                    "selector": ".entry-content, .entry-summary",
                    "type": "text"
                }
            ]
        }
        
        extraction_strategy = JsonCssExtractionStrategy(schema, verbose=True)
        
        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode="bypass"
        )
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(search_url, config=run_config)
            
            if result.extracted_content:
                books = json.loads(result.extracted_content)
                print(f"✅ Encontrados {len(books)} livros")
                return books
            else:
                print("❌ Nenhum livro encontrado")
                return []
    
    async def get_pdf_download_link(self, book_url):
        """
        Extrai o link de download do PDF de uma página de livro
        """
        print(f"📖 Acessando página do livro: {book_url}")
        
        browser_config = BrowserConfig(
            headless=True,
            verbose=True
        )
        
        # Estratégia para encontrar links de PDF
        schema = {
            "name": "PDF Links",
            "baseSelector": "body",
            "fields": [
                {
                    "name": "pdf_links",
                    "selector": "a[href*='.pdf'], a[href*='download'], a[href*='PDF']",
                    "type": "attribute",
                    "attribute": "href"
                },
                {
                    "name": "pdf_text",
                    "selector": "a[href*='.pdf'], a[href*='download'], a[href*='PDF']",
                    "type": "text"
                }
            ]
        }
        
        extraction_strategy = JsonCssExtractionStrategy(schema, verbose=True)
        
        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode="bypass",
            # Aguardar carregamento completo da página
            wait_for="networkidle"
        )
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(book_url, config=run_config)
            
            if result.extracted_content:
                data = json.loads(result.extracted_content)
                pdf_links = data.get('pdf_links', [])
                pdf_texts = data.get('pdf_text', [])
                
                # Filtrar e encontrar o melhor link de PDF
                for i, (link, text) in enumerate(zip(pdf_links, pdf_texts)):
                    if link and ('pdf' in link.lower() or 'download' in text.lower()):
                        # Converter para URL absoluta se necessário
                        if link.startswith('/'):
                            link = urljoin(self.base_url, link)
                        elif not link.startswith('http'):
                            link = urljoin(book_url, link)
                        
                        print(f"📄 Link de PDF encontrado: {link}")
                        return link
                
                print("❌ Nenhum link de PDF encontrado na página")
                return None
            else:
                print("❌ Erro ao extrair dados da página")
                return None
    
    async def download_pdf(self, pdf_url, filename):
        """
        Baixa o arquivo PDF
        """
        print(f"⬇️ Baixando PDF: {filename}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(pdf_url) as response:
                    if response.status == 200:
                        filepath = self.download_dir / filename
                        async with aiofiles.open(filepath, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                await f.write(chunk)
                        
                        print(f"✅ PDF baixado com sucesso: {filepath}")
                        return filepath
                    else:
                        print(f"❌ Erro ao baixar PDF: Status {response.status}")
                        return None
        except Exception as e:
            print(f"❌ Erro durante download: {str(e)}")
            return None
    
    def sanitize_filename(self, title):
        """
        Sanitiza o nome do arquivo para ser válido no sistema de arquivos
        """
        # Remove caracteres inválidos
        filename = re.sub(r'[<>:"/\\|?*]', '', title)
        # Remove espaços extras e substitui por underscore
        filename = re.sub(r'\s+', '_', filename.strip())
        # Limita o tamanho
        if len(filename) > 100:
            filename = filename[:100]
        
        return f"{filename}.pdf"
    
    async def download_book_by_keyword(self, keyword, book_index=0):
        """
        Fluxo completo: busca por palavra-chave e baixa o primeiro livro
        """
        try:
            # 1. Buscar livros
            books = await self.search_books(keyword)
            
            if not books:
                print("❌ Nenhum livro encontrado para a palavra-chave")
                return None
            
            # 2. Selecionar o primeiro livro (ou índice especificado)
            if book_index >= len(books):
                book_index = 0
            
            selected_book = books[book_index]
            book_title = selected_book.get('title', 'Unknown')
            book_url = selected_book.get('link', '')
            
            if not book_url:
                print("❌ URL do livro não encontrada")
                return None
            
            print(f"📚 Livro selecionado: {book_title}")
            print(f"🔗 URL: {book_url}")
            
            # 3. Obter link de download do PDF
            pdf_url = await self.get_pdf_download_link(book_url)
            
            if not pdf_url:
                print("❌ Link de PDF não encontrado")
                return None
            
            # 4. Baixar o PDF
            filename = self.sanitize_filename(book_title)
            filepath = await self.download_pdf(pdf_url, filename)
            
            return filepath
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {str(e)}")
            return None

async def main():
    """
    Função principal para demonstrar o uso
    """
    downloader = OceanPDFDownloader()
    
    # Exemplo de uso
    keyword = "data science"
    print(f"🚀 Iniciando automação para palavra-chave: '{keyword}'")
    
    # Baixar o primeiro livro encontrado
    result = await downloader.download_book_by_keyword(keyword, book_index=0)
    
    if result:
        print(f"🎉 Download concluído com sucesso: {result}")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
