#!/usr/bin/env python3
"""
Versão que simula o clique no botão de imagem do PDF
Baseado na análise do site: https://media.oceanofpdf.com/pdf-button.jpg
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote

async def download_ocean_pdf_button_click(keyword="data science", download_dir="./downloads"):
    """
    Versão que simula o clique no botão de imagem do PDF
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
        'Upgrade-Insecure-Requests': '1',
        'Referer': 'https://oceanofpdf.com/'
    }
    
    # URL de busca
    search_url = f"https://oceanofpdf.com/?s={quote(keyword)}"
    print(f"🔗 URL de busca: {search_url}")
    
    try:
        async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=60)) as session:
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
                    
                    # 5. Encontrar o botão de imagem do PDF
                    book_soup = BeautifulSoup(book_html, 'html.parser')
                    
                    # Procurar pelo botão de imagem específico
                    pdf_button = book_soup.find('input', {
                        'type': 'image',
                        'src': lambda x: x and 'pdf-button.jpg' in x
                    })
                    
                    if not pdf_button:
                        print("❌ Botão de PDF não encontrado")
                        return None
                    
                    print("✅ Botão de PDF encontrado!")
                    
                    # Encontrar o formulário pai
                    form = pdf_button.find_parent('form')
                    if not form:
                        print("❌ Formulário não encontrado")
                        return None
                    
                    # Extrair dados do formulário
                    form_action = form.get('action')
                    if not form_action.startswith('http'):
                        form_action = urljoin('https://oceanofpdf.com/', form_action)
                    
                    print(f"🔗 URL do POST: {form_action}")
                    
                    # Encontrar inputs hidden
                    hidden_inputs = {}
                    for input_tag in form.find_all('input', type='hidden'):
                        name = input_tag.get('name')
                        value = input_tag.get('value')
                        if name and value:
                            hidden_inputs[name] = value
                    
                    print(f"📄 Dados do formulário: {hidden_inputs}")
                    
                    # 6. Simular o clique no botão de imagem
                    # Adicionar coordenadas do clique (como se fosse um clique real)
                    hidden_inputs['x'] = '70'  # Coordenada X do clique
                    hidden_inputs['y'] = '96'  # Coordenada Y do clique
                    
                    # Determinar nome do arquivo
                    filename = hidden_inputs.get('filename', 'book.pdf')
                    if not filename.endswith('.pdf'):
                        filename += '.pdf'
                    
                    # Limpar nome do arquivo
                    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
                    filename = re.sub(r'\s+', '_', filename.strip())
                    
                    filepath = download_path / filename
                    
                    print(f"⬇️ Simulando clique no botão de PDF...")
                    print(f"📁 Arquivo será salvo como: {filename}")
                    
                    # Headers específicos para o POST (simulando clique no botão)
                    post_headers = headers.copy()
                    post_headers.update({
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'Origin': 'https://oceanofpdf.com',
                        'Referer': first_book_url
                    })
                    
                    try:
                        # Fazer POST para baixar o PDF
                        print("⏳ Aguardando resposta do servidor...")
                        async with session.post(form_action, data=hidden_inputs, headers=post_headers) as pdf_response:
                            print(f"📡 Status da resposta: {pdf_response.status}")
                            
                            if pdf_response.status == 200:
                                # Verificar headers da resposta
                                content_type = pdf_response.headers.get('content-type', '').lower()
                                content_length = pdf_response.headers.get('content-length', '0')
                                content_disposition = pdf_response.headers.get('content-disposition', '')
                                
                                print(f"📄 Content-Type: {content_type}")
                                print(f"📄 Content-Length: {content_length}")
                                print(f"📄 Content-Disposition: {content_disposition}")
                                
                                # Baixar o conteúdo
                                content = await pdf_response.read()
                                print(f"📦 Tamanho do conteúdo baixado: {len(content)} bytes")
                                
                                # Verificar se é PDF ou HTML
                                if content.startswith(b'%PDF'):
                                    # É um PDF real
                                    async with aiofiles.open(filepath, 'wb') as f:
                                        await f.write(content)
                                    
                                    print(f"✅ PDF baixado com sucesso: {filepath}")
                                    print(f"📁 Tamanho: {filepath.stat().st_size / 1024 / 1024:.2f} MB")
                                    return filepath
                                    
                                elif b'<html' in content[:1000].lower() or b'<!doctype' in content[:1000].lower():
                                    # É HTML - salvar para debug
                                    print("⚠️ Resposta é HTML, não PDF")
                                    debug_file = download_path / "debug_response.html"
                                    async with aiofiles.open(debug_file, 'w', encoding='utf-8') as f:
                                        await f.write(content.decode('utf-8', errors='ignore'))
                                    print(f"💾 Resposta HTML salva em: {debug_file}")
                                    
                                    # Tentar extrair link de redirecionamento
                                    html_content = content.decode('utf-8', errors='ignore')
                                    if 'window.location' in html_content or 'location.href' in html_content:
                                        print("🔄 Possível redirecionamento JavaScript detectado")
                                    
                                    return None
                                else:
                                    # Pode ser PDF ou outro formato
                                    async with aiofiles.open(filepath, 'wb') as f:
                                        await f.write(content)
                                    
                                    # Verificar se o arquivo é válido
                                    if filepath.exists() and filepath.stat().st_size > 1000:
                                        print(f"✅ Arquivo baixado: {filepath}")
                                        print(f"📁 Tamanho: {filepath.stat().st_size / 1024 / 1024:.2f} MB")
                                        return filepath
                                    else:
                                        print("❌ Arquivo baixado está vazio ou muito pequeno")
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
    print("🌊 Ocean PDF Downloader - Simulação de Clique no Botão")
    print("=" * 60)
    
    # Baixar livro sobre "data science"
    result = await download_ocean_pdf_button_click("data science")
    
    if result:
        print(f"🎉 Sucesso! Arquivo salvo em: {result}")
        print(f"📁 Tamanho: {result.stat().st_size / 1024 / 1024:.2f} MB")
    else:
        print("❌ Falha no download")

if __name__ == "__main__":
    asyncio.run(main())
