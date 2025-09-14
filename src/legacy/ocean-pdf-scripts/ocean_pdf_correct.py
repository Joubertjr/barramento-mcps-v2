#!/usr/bin/env python3
"""
Versão CORRIGIDA do Ocean PDF Downloader
Agora com o método correto de download via formulário POST
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote

async def download_ocean_pdf_correct(keyword="data science", download_dir="./downloads"):
    """
    Versão CORRIGIDA que funciona com o método POST do site!
    """
    
    # Criar diretório de download
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    print(f"🔍 Buscando '{keyword}' no Ocean of PDF...")
    
    # Headers que funcionaram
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
                
                # Encontrar links de livros
                book_links = []
                
                # Procurar por links que parecem ser de livros
                for link in soup.find_all('a', href=True):
                    href = link.get('href')
                    text = link.get_text().strip()
                    
                    # Critérios mais específicos para livros
                    if (href and 
                        'oceanofpdf.com' in href and 
                        '/?s=' not in href and 
                        '#' not in href and
                        text and
                        len(text) > 10 and
                        not any(word in text.lower() for word in ['home', 'about', 'contact', 'privacy', 'terms', 'search', 'new releases', 'genres', 'authors', 'languages', 'request', 'mission']) and
                        not any(word in href.lower() for word in ['/new-releases/', '/books-by-genre/', '/books-by-authors/', '/books-by-languages/', '/request-a-book/', '/contact-us/', '/our-mission/', '/listopia/', '/magazines-newspapers/', '/webnovels/', '/filter-genres-with-language/', '/recently-added/'])):
                        book_links.append((href, text))
                
                if not book_links:
                    print("❌ Nenhum livro encontrado")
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
                    
                    # 5. Encontrar formulário de download
                    book_soup = BeautifulSoup(book_html, 'html.parser')
                    
                    # Procurar pelo formulário de download
                    download_form = book_soup.find('form', action=lambda x: x and 'Fetching_Resource.php' in x)
                    
                    if not download_form:
                        print("❌ Formulário de download não encontrado")
                        return None
                    
                    print("✅ Formulário de download encontrado!")
                    
                    # Extrair dados do formulário
                    form_action = download_form.get('action')
                    if not form_action.startswith('http'):
                        form_action = urljoin('https://oceanofpdf.com/', form_action)
                    
                    # Encontrar inputs hidden
                    hidden_inputs = {}
                    for input_tag in download_form.find_all('input', type='hidden'):
                        name = input_tag.get('name')
                        value = input_tag.get('value')
                        if name and value:
                            hidden_inputs[name] = value
                    
                    print(f"📄 Dados do formulário: {hidden_inputs}")
                    
                    # 6. Fazer POST para baixar o PDF
                    filename = hidden_inputs.get('filename', 'book.pdf')
                    if not filename.endswith('.pdf'):
                        filename += '.pdf'
                    
                    # Limpar nome do arquivo
                    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
                    filename = re.sub(r'\s+', '_', filename.strip())
                    
                    filepath = download_path / filename
                    
                    print(f"⬇️ Baixando: {filename}")
                    print(f"🔗 URL do POST: {form_action}")
                    
                    try:
                        # Fazer POST para baixar o PDF
                        async with session.post(form_action, data=hidden_inputs) as pdf_response:
                            if pdf_response.status == 200:
                                # Verificar se é realmente um PDF
                                content_type = pdf_response.headers.get('content-type', '').lower()
                                content_disposition = pdf_response.headers.get('content-disposition', '')
                                
                                print(f"📄 Content-Type: {content_type}")
                                print(f"📄 Content-Disposition: {content_disposition}")
                                
                                if 'pdf' in content_type or 'pdf' in content_disposition.lower() or filename.endswith('.pdf'):
                                    async with aiofiles.open(filepath, 'wb') as f:
                                        async for chunk in pdf_response.content.iter_chunked(8192):
                                            await f.write(chunk)
                                    
                                    # Verificar se o arquivo foi baixado corretamente
                                    if filepath.exists() and filepath.stat().st_size > 1000:  # Pelo menos 1KB
                                        print(f"✅ Download concluído: {filepath}")
                                        return filepath
                                    else:
                                        print("❌ Arquivo baixado está vazio ou muito pequeno")
                                        return None
                                else:
                                    print(f"❌ Conteúdo não é PDF: {content_type}")
                                    # Salvar para debug
                                    debug_file = download_path / "debug_response.html"
                                    async with aiofiles.open(debug_file, 'w', encoding='utf-8') as f:
                                        content = await pdf_response.text()
                                        await f.write(content)
                                    print(f"💾 Resposta salva em: {debug_file}")
                                    return None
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
    print("🌊 Ocean PDF Downloader - Versão Corrigida")
    print("=" * 50)
    
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf_correct("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
        print(f"📁 Tamanho: {result.stat().st_size / 1024 / 1024:.2f} MB")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
