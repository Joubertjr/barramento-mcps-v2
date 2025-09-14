#!/usr/bin/env python3
"""
Versão usando apenas aiohttp (que funcionou!)
Sem Crawl4AI para contornar problemas de timeout
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote

async def download_ocean_pdf_aiohttp(keyword="data science", download_dir="./downloads"):
    """
    Versão usando apenas aiohttp - que sabemos que funciona!
    """
    
    # Criar diretório de download
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🔍 Buscando '{keyword}' no Ocean of PDF...")
    
    # Headers que funcionaram no teste
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    # URL de busca
    search_url = f"https://oceanofpdf.com/?s={quote(keyword)}"
    print(f"🔗 URL de busca: {search_url}")
    
    try:
        async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=30)) as session:
            # 1. Fazer a busca
            print("📡 Acessando página de busca...")
            async with session.get(search_url) as response:
                if response.status != 200:
                    print(f"❌ Erro HTTP: {response.status}")
                    return None
                
                html = await response.text()
                print("✅ Página de busca carregada!")
                
                # 2. Extrair links usando BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                
                # Debug: mostrar título da página
                title = soup.find('title')
                if title:
                    print(f"📄 Título da página: {title.get_text()}")
                
                # Encontrar links de livros
                book_links = []
                
                # Estratégia 1: Procurar por artigos
                for article in soup.find_all('article'):
                    for link in article.find_all('a', href=True):
                        href = link.get('href')
                        text = link.get_text().strip()
                        
                        if (href and 
                            'oceanofpdf.com' in href and 
                            '/?s=' not in href and 
                            '#' not in href and
                            text and
                            len(text) > 10):
                            book_links.append((href, text))
                
                # Estratégia 2: Procurar por qualquer link que pareça ser de livro
                if not book_links:
                    for link in soup.find_all('a', href=True):
                        href = link.get('href')
                        text = link.get_text().strip()
                        
                        if (href and 
                            'oceanofpdf.com' in href and 
                            '/?s=' not in href and 
                            '#' not in href and
                            text and
                            len(text) > 5 and
                            not any(word in text.lower() for word in ['home', 'about', 'contact', 'privacy', 'terms', 'search'])):
                            book_links.append((href, text))
                
                if not book_links:
                    print("❌ Nenhum livro encontrado")
                    print("🔍 Salvando HTML para análise...")
                    
                    # Salvar HTML para debug
                    debug_file = download_path / "search_results.html"
                    async with aiofiles.open(debug_file, 'w', encoding='utf-8') as f:
                        await f.write(html)
                    print(f"💾 HTML salvo em: {debug_file}")
                    
                    # Mostrar alguns links encontrados
                    all_links = soup.find_all('a', href=True)
                    print(f"🔗 Total de links na página: {len(all_links)}")
                    for i, link in enumerate(all_links[:10]):
                        href = link.get('href')
                        text = link.get_text().strip()
                        print(f"   {i+1}. {text[:30]}... -> {href}")
                    
                    return None
                
                print(f"📚 Encontrados {len(book_links)} livros")
                
                # Mostrar os primeiros 3 livros encontrados
                for i, (url, title) in enumerate(book_links[:3]):
                    print(f"  {i+1}. {title[:50]}...")
                
                # 3. Pegar o primeiro livro
                first_book_url, first_book_title = book_links[0]
                print(f"📖 Acessando: {first_book_title}")
                print(f"🔗 URL: {first_book_url}")
                
                # Converter para URL absoluta se necessário
                if not first_book_url.startswith('http'):
                    first_book_url = urljoin('https://oceanofpdf.com/', first_book_url)
                
                # 4. Acessar a página do livro
                print("📡 Acessando página do livro...")
                async with session.get(first_book_url) as book_response:
                    if book_response.status != 200:
                        print(f"❌ Erro ao acessar livro: {book_response.status}")
                        return None
                    
                    book_html = await book_response.text()
                    print("✅ Página do livro carregada")
                    
                    # 5. Encontrar link do PDF
                    book_soup = BeautifulSoup(book_html, 'html.parser')
                    pdf_links = []
                    
                    # Procurar por links de PDF
                    for link in book_soup.find_all('a', href=True):
                        href = link.get('href')
                        text = link.get_text().strip().lower()
                        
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
                            text = link.get_text().strip().lower()
                            
                            if href and ('download' in href.lower() or 'download' in text or 'get' in text):
                                pdf_links.append(href)
                    
                    if not pdf_links:
                        print("❌ Nenhum link de download encontrado")
                        print("🔍 Salvando HTML do livro para análise...")
                        
                        # Salvar HTML do livro para debug
                        debug_file = download_path / "book_page.html"
                        async with aiofiles.open(debug_file, 'w', encoding='utf-8') as f:
                            await f.write(book_html)
                        print(f"💾 HTML do livro salvo em: {debug_file}")
                        
                        return None
                    
                    # 6. Pegar o primeiro link de PDF válido
                    pdf_url = pdf_links[0]
                    
                    # Converter para URL absoluta se necessário
                    if not pdf_url.startswith('http'):
                        pdf_url = urljoin(first_book_url, pdf_url)
                    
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
                        async with session.get(pdf_url) as pdf_response:
                            if pdf_response.status == 200:
                                async with aiofiles.open(filepath, 'wb') as f:
                                    async for chunk in pdf_response.content.iter_chunked(8192):
                                        await f.write(chunk)
                                
                                print(f"✅ Download concluído: {filepath}")
                                return filepath
                            else:
                                print(f"❌ Erro HTTP no download: {pdf_response.status}")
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
    print("🌊 Ocean PDF Downloader - Versão aiohttp")
    print("=" * 50)
    
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf_aiohttp("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
        print(f"📁 Tamanho: {result.stat().st_size / 1024 / 1024:.2f} MB")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
