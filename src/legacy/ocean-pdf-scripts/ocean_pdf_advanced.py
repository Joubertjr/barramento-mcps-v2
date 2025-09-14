#!/usr/bin/env python3
"""
Automação Avançada para download de PDFs do Ocean of PDF
Versão com tratamento de erros e múltiplas estratégias
"""

import asyncio
import os
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, quote
import aiohttp
import aiofiles
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy
import json
from typing import List, Dict, Optional

class AdvancedOceanPDFDownloader:
    def __init__(self, download_dir="./downloads", max_retries=3):
        self.base_url = "https://oceanofpdf.com"
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        self.max_retries = max_retries
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_books_advanced(self, keyword: str) -> List[Dict]:
        """
        Busca avançada com múltiplas estratégias
        """
        print(f"🔍 Buscando livros com: '{keyword}'")
        
        # Múltiplas URLs de busca para tentar
        search_urls = [
            f"{self.base_url}/?s={quote(keyword)}",
            f"{self.base_url}/search/{quote(keyword)}",
            f"{self.base_url}/?search={quote(keyword)}"
        ]
        
        browser_config = BrowserConfig(
            headless=True,
            verbose=False,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        # Schema mais abrangente para capturar diferentes estruturas
        schema = {
            "name": "Search Results",
            "baseSelector": "article, .post, .book-item, .search-result",
            "fields": [
                {
                    "name": "title",
                    "selector": "h1 a, h2 a, h3 a, .entry-title a, .book-title a, .title a",
                    "type": "text"
                },
                {
                    "name": "link",
                    "selector": "h1 a, h2 a, h3 a, .entry-title a, .book-title a, .title a",
                    "type": "attribute",
                    "attribute": "href"
                },
                {
                    "name": "description",
                    "selector": ".entry-content, .entry-summary, .book-description, .excerpt",
                    "type": "text"
                },
                {
                    "name": "author",
                    "selector": ".author, .book-author, .by-author",
                    "type": "text"
                }
            ]
        }
        
        extraction_strategy = JsonCssExtractionStrategy(schema, verbose=False)
        
        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode="bypass",
            wait_for="networkidle",
            delay_before_return_html=2.0  # Aguardar carregamento
        )
        
        all_books = []
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            for url in search_urls:
                try:
                    print(f"🔗 Tentando URL: {url}")
                    result = await crawler.arun(url, config=run_config)
                    
                    if result.extracted_content:
                        books = json.loads(result.extracted_content)
                        if books:
                            print(f"✅ Encontrados {len(books)} livros em {url}")
                            all_books.extend(books)
                            break  # Se encontrou resultados, para de tentar outras URLs
                        else:
                            print(f"⚠️ Nenhum resultado em {url}")
                    else:
                        print(f"⚠️ Erro ao extrair dados de {url}")
                        
                except Exception as e:
                    print(f"❌ Erro ao acessar {url}: {str(e)}")
                    continue
        
        # Remover duplicatas baseado no link
        unique_books = []
        seen_links = set()
        for book in all_books:
            link = book.get('link', '')
            if link and link not in seen_links:
                seen_links.add(link)
                unique_books.append(book)
        
        print(f"📚 Total de livros únicos encontrados: {len(unique_books)}")
        return unique_books
    
    async def find_pdf_links_advanced(self, book_url: str) -> List[str]:
        """
        Encontra links de PDF usando múltiplas estratégias
        """
        print(f"📖 Analisando página: {book_url}")
        
        browser_config = BrowserConfig(
            headless=True,
            verbose=False
        )
        
        # Schema para capturar diferentes tipos de links de PDF
        schema = {
            "name": "PDF Links",
            "baseSelector": "body",
            "fields": [
                {
                    "name": "all_links",
                    "selector": "a",
                    "type": "attribute",
                    "attribute": "href"
                },
                {
                    "name": "link_texts",
                    "selector": "a",
                    "type": "text"
                },
                {
                    "name": "download_buttons",
                    "selector": ".download, .btn-download, .pdf-download, [class*='download']",
                    "type": "attribute",
                    "attribute": "href"
                }
            ]
        }
        
        extraction_strategy = JsonCssExtractionStrategy(schema, verbose=False)
        
        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode="bypass",
            wait_for="networkidle",
            delay_before_return_html=3.0,
            # Executar JavaScript para revelar links dinâmicos
            js_code=[
                "window.scrollTo(0, document.body.scrollHeight);",
                "await new Promise(r => setTimeout(r, 2000));",
                "// Clicar em botões que podem revelar links de download",
                "document.querySelectorAll('button, .btn, [onclick]').forEach(btn => {",
                "  if (btn.textContent.toLowerCase().includes('download') || btn.textContent.toLowerCase().includes('pdf')) {",
                "    btn.click();",
                "  }",
                "});",
                "await new Promise(r => setTimeout(r, 1000));"
            ]
        )
        
        pdf_links = []
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            try:
                result = await crawler.arun(book_url, config=run_config)
                
                if result.extracted_content:
                    data = json.loads(result.extracted_content)
                    all_links = data.get('all_links', [])
                    link_texts = data.get('link_texts', [])
                    download_buttons = data.get('download_buttons', [])
                    
                    # Estratégia 1: Links que contêm 'pdf' na URL
                    for link in all_links:
                        if link and 'pdf' in link.lower():
                            pdf_links.append(link)
                    
                    # Estratégia 2: Links com texto indicando download/PDF
                    for link, text in zip(all_links, link_texts):
                        if link and text:
                            text_lower = text.lower()
                            if any(keyword in text_lower for keyword in ['download', 'pdf', 'baixar', 'get pdf']):
                                pdf_links.append(link)
                    
                    # Estratégia 3: Botões de download
                    pdf_links.extend(download_buttons)
                    
                    # Converter URLs relativas para absolutas
                    absolute_links = []
                    for link in pdf_links:
                        if link:
                            if link.startswith('/'):
                                link = urljoin(self.base_url, link)
                            elif not link.startswith('http'):
                                link = urljoin(book_url, link)
                            absolute_links.append(link)
                    
                    # Remover duplicatas
                    unique_links = list(set(absolute_links))
                    print(f"📄 Encontrados {len(unique_links)} links de PDF")
                    
                    return unique_links
                else:
                    print("❌ Erro ao extrair dados da página")
                    return []
                    
            except Exception as e:
                print(f"❌ Erro ao analisar página: {str(e)}")
                return []
    
    async def download_pdf_with_retry(self, pdf_url: str, filename: str) -> Optional[Path]:
        """
        Baixa PDF com retry automático
        """
        print(f"⬇️ Baixando: {filename}")
        print(f"🔗 URL: {pdf_url}")
        
        for attempt in range(self.max_retries):
            try:
                async with self.session.get(pdf_url, allow_redirects=True) as response:
                    if response.status == 200:
                        # Verificar se é realmente um PDF
                        content_type = response.headers.get('content-type', '').lower()
                        if 'pdf' in content_type or pdf_url.lower().endswith('.pdf'):
                            filepath = self.download_dir / filename
                            
                            async with aiofiles.open(filepath, 'wb') as f:
                                async for chunk in response.content.iter_chunked(8192):
                                    await f.write(chunk)
                            
                            # Verificar se o arquivo foi baixado corretamente
                            if filepath.exists() and filepath.stat().st_size > 0:
                                print(f"✅ Download concluído: {filepath}")
                                return filepath
                            else:
                                print(f"⚠️ Arquivo vazio ou não criado (tentativa {attempt + 1})")
                        else:
                            print(f"⚠️ Conteúdo não é PDF: {content_type} (tentativa {attempt + 1})")
                    else:
                        print(f"⚠️ Status HTTP {response.status} (tentativa {attempt + 1})")
                        
            except Exception as e:
                print(f"⚠️ Erro na tentativa {attempt + 1}: {str(e)}")
            
            if attempt < self.max_retries - 1:
                print(f"🔄 Tentando novamente em 2 segundos...")
                await asyncio.sleep(2)
        
        print(f"❌ Falha no download após {self.max_retries} tentativas")
        return None
    
    def sanitize_filename(self, title: str) -> str:
        """
        Sanitiza nome do arquivo
        """
        # Remove caracteres inválidos
        filename = re.sub(r'[<>:"/\\|?*]', '', title)
        # Remove espaços extras
        filename = re.sub(r'\s+', '_', filename.strip())
        # Remove caracteres especiais
        filename = re.sub(r'[^\w\-_\.]', '', filename)
        # Limita tamanho
        if len(filename) > 100:
            filename = filename[:100]
        
        return f"{filename}.pdf"
    
    async def download_book_workflow(self, keyword: str, book_index: int = 0) -> Optional[Path]:
        """
        Fluxo completo de download
        """
        try:
            # 1. Buscar livros
            books = await self.search_books_advanced(keyword)
            
            if not books:
                print("❌ Nenhum livro encontrado")
                return None
            
            # 2. Selecionar livro
            if book_index >= len(books):
                book_index = 0
                print(f"⚠️ Índice {book_index} inválido, usando primeiro livro")
            
            selected_book = books[book_index]
            book_title = selected_book.get('title', 'Unknown_Book')
            book_url = selected_book.get('link', '')
            
            print(f"📚 Livro selecionado: {book_title}")
            print(f"🔗 URL: {book_url}")
            
            # 3. Encontrar links de PDF
            pdf_links = await self.find_pdf_links_advanced(book_url)
            
            if not pdf_links:
                print("❌ Nenhum link de PDF encontrado")
                return None
            
            # 4. Tentar baixar cada link até conseguir
            filename = self.sanitize_filename(book_title)
            
            for i, pdf_url in enumerate(pdf_links):
                print(f"🔄 Tentando link {i + 1}/{len(pdf_links)}")
                result = await self.download_pdf_with_retry(pdf_url, filename)
                if result:
                    return result
            
            print("❌ Todos os links de PDF falharam")
            return None
            
        except Exception as e:
            print(f"❌ Erro no workflow: {str(e)}")
            return None

async def main():
    """
    Exemplo de uso
    """
    async with AdvancedOceanPDFDownloader() as downloader:
        keyword = "data science"
        print(f"🚀 Iniciando automação para: '{keyword}'")
        
        result = await downloader.download_book_workflow(keyword, book_index=0)
        
        if result:
            print(f"🎉 Sucesso! Arquivo salvo em: {result}")
        else:
            print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
