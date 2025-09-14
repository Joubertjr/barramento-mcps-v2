#!/usr/bin/env python3
"""
Ocean PDF Downloader - Versão Interativa
Pergunta ao usuário: tema, quantas páginas ou quantos livros baixar
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, quote

async def download_single_book(session, book_url, book_title, download_path, headers):
    """
    Baixa um único livro
    """
    print(f"\n📖 Processando: {book_title}")
    print(f"🔗 URL: {book_url}")
    
    try:
        # 1. Acessar a página do livro
        print("📡 Acessando página do livro...")
        async with session.get(book_url) as book_response:
            if book_response.status != 200:
                print(f"❌ Erro ao acessar livro: {book_response.status}")
                return None
            
            book_html = await book_response.text()
            print("✅ Página do livro carregada")
            
            # 2. Encontrar o botão de imagem do PDF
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
            
            # 3. Encontrar o formulário pai
            form = pdf_button.find_parent('form')
            if not form:
                print("❌ Formulário não encontrado")
                return None
            
            # 4. Extrair dados do formulário
            form_action = form.get('action')
            if not form_action.startswith('http'):
                form_action = urljoin('https://oceanofpdf.com/', form_action)
            
            print(f"🔗 URL do POST: {form_action}")
            
            # 5. Encontrar inputs hidden
            hidden_inputs = {}
            for input_tag in form.find_all('input', type='hidden'):
                name = input_tag.get('name')
                value = input_tag.get('value')
                if name and value:
                    hidden_inputs[name] = value
            
            print(f"📄 Dados do formulário: {hidden_inputs}")
            
            # 6. Simular o clique no botão de imagem
            hidden_inputs['x'] = '70'  # Coordenada X do clique
            hidden_inputs['y'] = '96'  # Coordenada Y do clique
            
            # 7. Determinar nome do arquivo
            filename = hidden_inputs.get('filename', 'book.pdf')
            if not filename.endswith('.pdf'):
                filename += '.pdf'
            
            # Limpar nome do arquivo
            filename = re.sub(r'[<>:"/\\|?*]', '', filename)
            filename = re.sub(r'\s+', '_', filename.strip())
            
            filepath = download_path / filename
            
            print(f"⬇️ Simulando clique no botão de PDF...")
            print(f"📁 Arquivo será salvo como: {filename}")
            
            # 8. Headers específicos para o POST
            post_headers = headers.copy()
            post_headers.update({
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': 'https://oceanofpdf.com',
                'Referer': book_url
            })
            
            try:
                # 9. Fazer POST para baixar o PDF
                print("⏳ Aguardando resposta do servidor...")
                async with session.post(form_action, data=hidden_inputs, headers=post_headers) as pdf_response:
                    print(f"📡 Status da resposta: {pdf_response.status}")
                    
                    if pdf_response.status == 200:
                        # Ler o conteúdo da resposta
                        content = await pdf_response.text()
                        print(f"📦 Tamanho do conteúdo baixado: {len(content)} bytes")
                        
                        # Procurar pelo redirecionamento automático
                        redirect_match = re.search(r'<meta http-equiv="Refresh" content="(\d+);url=([^"]+)"', content)
                        
                        if redirect_match:
                            delay_seconds = int(redirect_match.group(1))
                            pdf_url = redirect_match.group(2)
                            print(f"🎯 Link real do PDF encontrado: {pdf_url}")
                            print(f"⏰ Aguardando {delay_seconds} segundos para o redirecionamento...")
                            
                            # Aguardar o tempo especificado + um pouco mais
                            await asyncio.sleep(delay_seconds + 2)
                            
                            # 10. Baixar o PDF real
                            print("⬇️ Baixando o PDF real...")
                            async with session.get(pdf_url) as real_pdf_response:
                                if real_pdf_response.status == 200:
                                    # Verificar se é realmente um PDF
                                    content_type = real_pdf_response.headers.get('content-type', '').lower()
                                    content_length = real_pdf_response.headers.get('content-length', '0')
                                    
                                    print(f"📄 Content-Type: {content_type}")
                                    print(f"📄 Content-Length: {content_length}")
                                    
                                    # Baixar o conteúdo
                                    pdf_content = await real_pdf_response.read()
                                    print(f"📦 Conteúdo baixado: {len(pdf_content)} bytes")
                                    
                                    # Verificar se é realmente um PDF pelos primeiros bytes
                                    if pdf_content.startswith(b'%PDF'):
                                        async with aiofiles.open(filepath, 'wb') as f:
                                            await f.write(pdf_content)
                                        
                                        print(f"✅ PDF baixado com sucesso: {filepath}")
                                        print(f"📁 Tamanho: {filepath.stat().st_size / 1024 / 1024:.2f} MB")
                                        return filepath
                                    else:
                                        # Salvar para debug mesmo assim
                                        async with aiofiles.open(filepath, 'wb') as f:
                                            await f.write(pdf_content)
                                        
                                        print(f"⚠️ Conteúdo baixado (pode não ser PDF): {filepath}")
                                        print(f"📁 Tamanho: {filepath.stat().st_size / 1024 / 1024:.2f} MB")
                                        
                                        # Verificar se o arquivo é grande o suficiente para ser um PDF
                                        if filepath.stat().st_size > 100000:  # > 100KB
                                            print("✅ Arquivo grande o suficiente, provavelmente é um PDF válido")
                                            return filepath
                                        else:
                                            print("❌ Arquivo muito pequeno, provavelmente não é um PDF válido")
                                            return None
                                else:
                                    print(f"❌ Erro ao baixar PDF real: {real_pdf_response.status}")
                                    return None
                        else:
                            print("❌ Redirecionamento automático não encontrado")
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

async def get_books_from_page(session, page_url, headers):
    """
    Extrai todos os livros de uma página específica
    """
    print(f"\n🔍 Analisando página: {page_url}")
    
    try:
        async with session.get(page_url) as response:
            if response.status != 200:
                print(f"❌ Erro HTTP: {response.status}")
                return []
            
            html = await response.text()
            print("✅ Página carregada!")
            
            # Extrair links usando BeautifulSoup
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
            
            print(f"📚 Encontrados {len(book_links)} livros nesta página")
            
            # Mostrar todos os livros encontrados
            for i, (url, title) in enumerate(book_links):
                print(f"  {i+1}. {title[:50]}...")
            
            return book_links
            
    except Exception as e:
        print(f"❌ Erro ao analisar página: {str(e)}")
        return []

async def find_pages_up_to_limit(session, search_url, max_pages, headers):
    """
    Encontra páginas até o limite especificado
    """
    print(f"🔍 Procurando até {max_pages} páginas de resultados...")
    
    all_pages = [search_url]  # Página 1
    
    for page_num in range(2, max_pages + 1):
        page_url = f"https://oceanofpdf.com/page/{page_num}/?s={quote('data science')}"
        print(f"🔍 Verificando página {page_num}: {page_url}")
        
        try:
            async with session.get(page_url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Verificar se há livros nesta página
                    book_links = []
                    for link in soup.find_all('a', href=True):
                        href = link.get('href')
                        text = link.get_text().strip()
                        
                        if (href and 
                            'oceanofpdf.com' in href and 
                            '/?s=' not in href and 
                            '#' not in href and
                            text and
                            len(text) > 10 and
                            not any(word in text.lower() for word in ['home', 'about', 'contact', 'privacy', 'terms', 'search', 'new releases', 'genres', 'authors', 'languages', 'request', 'mission']) and
                            not any(word in href.lower() for word in ['/new-releases/', '/books-by-genre/', '/books-by-authors/', '/books-by-languages/', '/request-a-book/', '/contact-us/', '/our-mission/', '/listopia/', '/magazines-newspapers/', '/webnovels/', '/filter-genres-with-language/', '/recently-added/'])):
                            book_links.append((href, text))
                    
                    if book_links:
                        print(f"✅ Página {page_num} encontrada com {len(book_links)} livros")
                        all_pages.append(page_url)
                    else:
                        print(f"❌ Página {page_num} não tem livros - fim das páginas")
                        break
                else:
                    print(f"❌ Página {page_num} não existe (status {response.status})")
                    break
                    
        except Exception as e:
            print(f"❌ Erro ao verificar página {page_num}: {str(e)}")
            break
    
    print(f"📄 Total de páginas encontradas: {len(all_pages)}")
    return all_pages

def get_user_input():
    """
    Pede informações ao usuário
    """
    print("🌊 Ocean PDF Downloader - Versão Interativa")
    print("=" * 50)
    
    # Perguntar o tema
    theme = input("📚 Qual o tema que você quer buscar? (ex: data science, python, machine learning): ").strip()
    if not theme:
        theme = "data science"
        print(f"📚 Usando tema padrão: {theme}")
    
    print(f"\n📚 Tema escolhido: {theme}")
    
    # Perguntar o tipo de limite
    print("\n🔢 Como você quer limitar o download?")
    print("1. Por número de páginas (ex: 2 páginas)")
    print("2. Por número de livros (ex: 10 livros)")
    
    while True:
        choice = input("\nEscolha (1 ou 2): ").strip()
        if choice == "1":
            # Limite por páginas
            while True:
                try:
                    max_pages = int(input("📄 Quantas páginas você quer baixar? (ex: 2): ").strip())
                    if max_pages > 0:
                        break
                    else:
                        print("❌ Digite um número maior que 0")
                except ValueError:
                    print("❌ Digite um número válido")
            
            return theme, "pages", max_pages
            
        elif choice == "2":
            # Limite por livros
            while True:
                try:
                    max_books = int(input("📚 Quantos livros você quer baixar? (ex: 10): ").strip())
                    if max_books > 0:
                        break
                    else:
                        print("❌ Digite um número maior que 0")
                except ValueError:
                    print("❌ Digite um número válido")
            
            return theme, "books", max_books
            
        else:
            print("❌ Escolha 1 ou 2")

async def download_ocean_pdfs_interactive():
    """
    Versão interativa que pergunta ao usuário
    """
    
    # Obter informações do usuário
    theme, limit_type, limit_value = get_user_input()
    
    # Criar diretório de download
    download_path = Path("./downloads")
    download_path.mkdir(exist_ok=True)
    
    print(f"\n🔍 Buscando '{theme}' no Ocean of PDF...")
    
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
    search_url = f"https://oceanofpdf.com/?s={quote(theme)}"
    print(f"🔗 URL de busca: {search_url}")
    
    try:
        async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=120)) as session:
            
            if limit_type == "pages":
                # Limite por páginas
                print(f"📄 Baixando até {limit_value} páginas...")
                all_pages = await find_pages_up_to_limit(session, search_url, limit_value, headers)
                
                # Coletar todos os livros de todas as páginas
                all_books = []
                for page_url in all_pages:
                    books = await get_books_from_page(session, page_url, headers)
                    all_books.extend(books)
                
            else:
                # Limite por livros
                print(f"📚 Baixando até {limit_value} livros...")
                
                # Começar com a primeira página
                all_books = []
                page_num = 1
                
                while len(all_books) < limit_value:
                    if page_num == 1:
                        page_url = search_url
                    else:
                        page_url = f"https://oceanofpdf.com/page/{page_num}/?s={quote(theme)}"
                    
                    print(f"🔍 Analisando página {page_num}...")
                    books = await get_books_from_page(session, page_url, headers)
                    
                    if not books:
                        print(f"❌ Página {page_num} não tem livros - fim das páginas")
                        break
                    
                    # Adicionar livros até o limite
                    remaining_books = limit_value - len(all_books)
                    books_to_add = books[:remaining_books]
                    all_books.extend(books_to_add)
                    
                    if len(all_books) >= limit_value:
                        break
                    
                    page_num += 1
            
            if not all_books:
                print("❌ Nenhum livro encontrado")
                return []
            
            print(f"\n📚 TOTAL: {len(all_books)} livros encontrados")
            
            # Baixar os livros
            downloaded_files = []
            
            for i, (book_url, book_title) in enumerate(all_books):
                print(f"\n{'='*60}")
                print(f"📚 LIVRO {i+1}/{len(all_books)}")
                print(f"{'='*60}")
                
                # Converter para URL absoluta se necessário
                if not book_url.startswith('http'):
                    book_url = urljoin('https://oceanofpdf.com/', book_url)
                
                # Baixar o livro
                result = await download_single_book(session, book_url, book_title, download_path, headers)
                
                if result:
                    downloaded_files.append(result)
                    print(f"✅ Sucesso: {result.name}")
                else:
                    print(f"❌ Falha: {book_title}")
                
                # Pequena pausa entre downloads
                if i < len(all_books) - 1:
                    print("⏳ Aguardando 3 segundos antes do próximo download...")
                    await asyncio.sleep(3)
            
            return downloaded_files
                        
    except Exception as e:
        print(f"❌ Erro geral: {str(e)}")
        return []

async def main():
    """
    Função principal
    """
    results = await download_ocean_pdfs_interactive()
    
    print(f"\n{'='*60}")
    print("📊 RESUMO FINAL")
    print(f"{'='*60}")
    
    if results:
        print(f"🎉 Sucesso! {len(results)} livros baixados:")
        total_size = 0
        for file_path in results:
            size_mb = file_path.stat().st_size / 1024 / 1024
            total_size += size_mb
            print(f"  📄 {file_path.name} - {size_mb:.2f} MB")
        
        print(f"\n📁 Total baixado: {total_size:.2f} MB")
        print(f"📂 Pasta: downloads/")
    else:
        print("❌ Nenhum livro foi baixado com sucesso")

if __name__ == "__main__":
    asyncio.run(main())
