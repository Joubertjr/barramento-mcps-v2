#!/usr/bin/env python3
"""
Versão usando Crawl4AI Docker
Para quando você quer usar o Crawl4AI como serviço
"""

import asyncio
import aiohttp
import aiofiles
import json
from pathlib import Path
from crawl4ai import Crawl4aiDockerClient

async def download_with_docker(keyword="data science", download_dir="./downloads"):
    """
    Usando Crawl4AI Docker para download
    """
    
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🐳 Usando Crawl4AI Docker para buscar '{keyword}'...")
    
    # Conectar ao Docker do Crawl4AI
    docker_client = Crawl4aiDockerClient()
    
    try:
        # 1. Buscar livros
        search_url = f"https://oceanofpdf.com/?s={keyword.replace(' ', '+')}"
        
        search_config = {
            "urls": [search_url],
            "extraction_strategy": {
                "type": "json_css",
                "schema": {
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
            },
            "wait_for": "networkidle",
            "js_code": [
                "window.scrollTo(0, document.body.scrollHeight);",
                "await new Promise(r => setTimeout(r, 2000));"
            ]
        }
        
        # Executar busca
        search_result = await docker_client.crawl(search_config)
        
        if not search_result or not search_result.get('results'):
            print("❌ Nenhum resultado encontrado")
            return None
        
        # Pegar primeiro resultado
        first_result = search_result['results'][0]
        extracted_data = json.loads(first_result.get('extracted_content', '[]'))
        
        if not extracted_data:
            print("❌ Nenhum livro encontrado")
            return None
        
        # Pegar primeiro livro
        first_book = extracted_data[0]
        book_title = first_book.get('title', 'Unknown')
        book_url = first_book.get('link', '')
        
        print(f"📚 Livro encontrado: {book_title}")
        print(f"🔗 URL: {book_url}")
        
        # 2. Acessar página do livro
        book_config = {
            "urls": [book_url],
            "extraction_strategy": {
                "type": "json_css",
                "schema": {
                    "name": "PDF Links",
                    "baseSelector": "body",
                    "fields": [
                        {
                            "name": "pdf_links",
                            "selector": "a[href*='.pdf'], a[href*='download']",
                            "type": "attribute",
                            "attribute": "href"
                        }
                    ]
                }
            },
            "wait_for": "networkidle",
            "js_code": [
                "window.scrollTo(0, document.body.scrollHeight);",
                "await new Promise(r => setTimeout(r, 3000));",
                "document.querySelectorAll('button, .btn').forEach(btn => {",
                "  if (btn.textContent.toLowerCase().includes('download')) {",
                "    btn.click();",
                "  }",
                "});",
                "await new Promise(r => setTimeout(r, 2000));"
            ]
        }
        
        # Executar extração do PDF
        book_result = await docker_client.crawl(book_config)
        
        if not book_result or not book_result.get('results'):
            print("❌ Erro ao acessar página do livro")
            return None
        
        # Extrair links de PDF
        book_data = json.loads(book_result['results'][0].get('extracted_content', '[]'))
        pdf_links = book_data[0].get('pdf_links', []) if book_data else []
        
        if not pdf_links:
            print("❌ Nenhum link de PDF encontrado")
            return None
        
        # Pegar primeiro link de PDF
        pdf_url = pdf_links[0]
        
        # Converter para URL absoluta
        if pdf_url.startswith('/'):
            pdf_url = f"https://oceanofpdf.com{pdf_url}"
        elif not pdf_url.startswith('http'):
            pdf_url = f"https://oceanofpdf.com/{pdf_url}"
        
        print(f"📄 Link do PDF: {pdf_url}")
        
        # 3. Baixar PDF
        filename = re.sub(r'[<>:"/\\|?*]', '', book_title)
        filename = re.sub(r'\s+', '_', filename.strip())
        if len(filename) > 100:
            filename = filename[:100]
        filename += ".pdf"
        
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
    
    except Exception as e:
        print(f"❌ Erro: {str(e)}")
        return None
    
    finally:
        # Fechar conexão Docker
        await docker_client.close()

async def main():
    """
    Exemplo usando Docker
    """
    print("🐳 Iniciando com Crawl4AI Docker...")
    
    # Certifique-se de que o Docker está rodando:
    # docker run -d -p 11235:11235 --name crawl4ai --shm-size=1g unclecode/crawl4ai:latest
    
    result = await download_with_docker("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
