#!/usr/bin/env python3
"""
Script Python puro para automatizar download de PDFs do Ocean of PDF
Autor: Assistente IA
Data: 2024
"""

import requests
import time
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re


class OceanPDFDownloaderPython:
    """Classe para automatizar download de PDFs usando Python puro"""
    
    def __init__(self):
        """Inicializa o downloader"""
        self.base_url = "https://oceanofpdf.com"
        self.session = requests.Session()
        
        # Headers para simular navegador
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Diretório para downloads
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
    
    def search_books(self, keyword: str) -> list:
        """
        Busca livros por palavra-chave
        
        Args:
            keyword: Palavra-chave para busca
            
        Returns:
            Lista de dicionários com dados dos livros
        """
        print(f"🔍 Buscando livros com a palavra-chave: '{keyword}'")
        
        # URL de busca
        search_url = f"{self.base_url}/?s={keyword.replace(' ', '+')}"
        
        try:
            # Faz requisição
            response = self.session.get(search_url)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Encontra resultados de busca
            books = []
            
            # Procura por diferentes seletores possíveis
            selectors = [
                'article.post',
                '.post',
                '.entry',
                'article',
                '.search-result'
            ]
            
            for selector in selectors:
                articles = soup.select(selector)
                if articles:
                    print(f"📄 Encontrados {len(articles)} artigos com seletor: {selector}")
                    break
            
            if not articles:
                print("❌ Nenhum resultado encontrado")
                return books
            
            # Extrai dados dos livros
            for article in articles[:10]:  # Limita a 10 resultados
                try:
                    # Título e link
                    title_elem = article.find('h2') or article.find('h1') or article.find('h3')
                    if title_elem:
                        link_elem = title_elem.find('a')
                        if link_elem:
                            title = link_elem.get_text(strip=True)
                            link = link_elem.get('href')
                            
                            if link:
                                # Converte URL relativa para absoluta
                                if link.startswith('/'):
                                    link = urljoin(self.base_url, link)
                                
                                books.append({
                                    'title': title,
                                    'link': link
                                })
                
                except Exception as e:
                    print(f"⚠️ Erro ao processar artigo: {e}")
                    continue
            
            print(f"✅ Encontrados {len(books)} livros")
            return books
            
        except Exception as e:
            print(f"❌ Erro na busca: {e}")
            return []
    
    def get_book_details(self, book_url: str) -> dict:
        """
        Obtém detalhes de um livro específico
        
        Args:
            book_url: URL da página do livro
            
        Returns:
            Dicionário com dados do livro
        """
        print(f"📖 Acessando página do livro: {book_url}")
        
        try:
            # Faz requisição
            response = self.session.get(book_url)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extrai título
            title = ""
            title_elem = soup.find('h1') or soup.find('title')
            if title_elem:
                title = title_elem.get_text(strip=True)
            
            # Procura formulário de download (método preferido)
            download_form = None
            pdf_filename = ""
            pdf_id = ""
            
            # Procura por formulário POST para Fetching_Resource.php
            forms = soup.find_all('form', {'action': re.compile(r'Fetching_Resource\.php', re.IGNORECASE)})
            
            if forms:
                form = forms[0]
                action = form.get('action', '')
                method = form.get('method', 'GET').upper()
                
                if method == 'POST':
                    # Extrai campos hidden
                    hidden_inputs = form.find_all('input', {'type': 'hidden'})
                    for input_elem in hidden_inputs:
                        name = input_elem.get('name', '')
                        value = input_elem.get('value', '')
                        
                        if name == 'filename':
                            pdf_filename = value
                        elif name == 'id':
                            pdf_id = value
                    
                    if pdf_filename and pdf_id:
                        # Converte URL relativa para absoluta
                        if action.startswith('/'):
                            action = urljoin(self.base_url, action)
                        elif not action.startswith('http'):
                            action = urljoin(book_url, action)
                        
                        download_form = {
                            'action': action,
                            'method': method,
                            'filename': pdf_filename,
                            'id': pdf_id
                        }
            
            # Se não encontrou formulário, procura links tradicionais
            pdf_url = ""
            pdf_text = ""
            
            if not download_form:
                # Diferentes seletores para encontrar PDF
                pdf_selectors = [
                    'a[href*=".pdf"]',
                    'a[href*="download"]',
                    'a[href*="PDF"]',
                    'a:contains("PDF")',
                    'a:contains("Download")',
                    'a:contains("pdf")'
                ]
                
                for selector in pdf_selectors:
                    try:
                        if ':contains(' in selector:
                            # Para seletores com :contains, usa find_all com text
                            text_to_find = selector.split(':contains("')[1].split('")')[0]
                            links = soup.find_all('a', string=re.compile(text_to_find, re.IGNORECASE))
                        else:
                            links = soup.select(selector)
                        
                        if links:
                            for link in links:
                                href = link.get('href', '')
                                text = link.get_text(strip=True)
                                
                                # Verifica se é um link válido para PDF
                                if (href and 
                                    ('.pdf' in href.lower() or 
                                     'download' in href.lower() or 
                                     'pdf' in text.lower())):
                                    
                                    # Converte URL relativa para absoluta
                                    if href.startswith('/'):
                                        href = urljoin(self.base_url, href)
                                    
                                    pdf_url = href
                                    pdf_text = text
                                    break
                            
                            if pdf_url:
                                break
                    
                    except Exception as e:
                        continue
                
                # Se não encontrou com seletores específicos, procura por qualquer link
                if not pdf_url:
                    all_links = soup.find_all('a', href=True)
                    for link in all_links:
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        if ('.pdf' in href.lower() or 
                            'download' in text.lower() or 
                            'pdf' in text.lower()):
                            
                            if href.startswith('/'):
                                href = urljoin(self.base_url, href)
                            
                            pdf_url = href
                            pdf_text = text
                            break
            
            return {
                'title': title,
                'pdf_url': pdf_url,
                'pdf_text': pdf_text,
                'download_form': download_form
            }
            
        except Exception as e:
            print(f"❌ Erro ao obter detalhes: {e}")
            return {}
    
    def download_pdf_via_form(self, download_form: dict, filename: str) -> bool:
        """
        Faz download do PDF via formulário POST
        
        Args:
            download_form: Dicionário com dados do formulário
            filename: Nome do arquivo para salvar
            
        Returns:
            True se download foi bem-sucedido
        """
        try:
            print(f"⬇️ Baixando PDF via formulário: {filename}")
            
            # Dados do formulário
            form_data = {
                'id': download_form['id'],
                'filename': download_form['filename']
            }
            
            # Faz requisição POST
            response = self.session.post(
                download_form['action'], 
                data=form_data, 
                stream=True,
                timeout=30
            )
            response.raise_for_status()
            
            # Verifica se é realmente um PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not download_form['filename'].lower().endswith('.pdf'):
                print(f"⚠️ Aviso: O arquivo pode não ser um PDF (Content-Type: {content_type})")
            
            # Salva o arquivo
            filepath = self.download_dir / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Verifica tamanho do arquivo
            file_size = filepath.stat().st_size
            if file_size < 1000:  # Menos de 1KB provavelmente é um erro
                print(f"⚠️ Aviso: Arquivo muito pequeno ({file_size} bytes)")
                filepath.unlink()  # Remove arquivo suspeito
                return False
            
            print(f"✅ PDF salvo em: {filepath} ({file_size} bytes)")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao baixar PDF via formulário: {e}")
            return False

    def download_pdf(self, pdf_url: str, filename: str) -> bool:
        """
        Faz download do PDF
        
        Args:
            pdf_url: URL do PDF
            filename: Nome do arquivo para salvar
            
        Returns:
            True se download foi bem-sucedido
        """
        try:
            print(f"⬇️ Baixando PDF: {filename}")
            
            # Faz requisição para o PDF
            response = self.session.get(pdf_url, stream=True)
            response.raise_for_status()
            
            # Verifica se é realmente um PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not pdf_url.lower().endswith('.pdf'):
                print(f"⚠️ Aviso: O arquivo pode não ser um PDF (Content-Type: {content_type})")
            
            # Salva o arquivo
            filepath = self.download_dir / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Verifica tamanho do arquivo
            file_size = filepath.stat().st_size
            if file_size < 1000:  # Menos de 1KB provavelmente é um erro
                print(f"⚠️ Aviso: Arquivo muito pequeno ({file_size} bytes)")
                filepath.unlink()  # Remove arquivo suspeito
                return False
            
            print(f"✅ PDF salvo em: {filepath} ({file_size} bytes)")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao baixar PDF: {e}")
            return False
    
    def download_first_book(self, keyword: str) -> bool:
        """
        Busca e baixa o primeiro livro encontrado
        
        Args:
            keyword: Palavra-chave para busca
            
        Returns:
            True se download foi bem-sucedido
        """
        try:
            # 1. Busca livros
            books = self.search_books(keyword)
            
            if not books:
                print("❌ Nenhum livro encontrado")
                return False
            
            # 2. Pega o primeiro livro
            first_book = books[0]
            book_title = first_book.get('title', 'Unknown')
            book_link = first_book.get('link', '')
            
            print(f"📚 Primeiro livro: {book_title}")
            print(f"🔗 Link: {book_link}")
            
            if not book_link:
                print("❌ Link do livro não encontrado")
                return False
            
            # 3. Obtém detalhes do livro
            book_details = self.get_book_details(book_link)
            
            if not book_details:
                print("❌ Não foi possível obter detalhes do livro")
                return False
            
            # 4. Procura método de download
            download_form = book_details.get('download_form')
            pdf_url = book_details.get('pdf_url', '')
            pdf_text = book_details.get('pdf_text', '')
            
            if download_form:
                print(f"🔍 Formulário de download encontrado:")
                print(f"  📁 Arquivo: {download_form['filename']}")
                print(f"  🆔 ID: {download_form['id']}")
                print(f"  🔗 URL: {download_form['action']}")
                
                # 5. Faz download via formulário
                filename = download_form['filename'] or f"{book_title.replace(' ', '_')}.pdf"
                success = self.download_pdf_via_form(download_form, filename)
                
            elif pdf_url:
                print(f"🔍 PDF encontrado: {pdf_text}")
                print(f"🔗 URL do PDF: {pdf_url}")
                
                # 5. Faz download via URL
                filename = f"{book_title.replace(' ', '_')}.pdf"
                success = self.download_pdf(pdf_url, filename)
                
            else:
                print("❌ Método de download não encontrado")
                return False
            
            return success
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")
            return False
    
    def download_multiple_books(self, keyword: str, max_books: int = 5) -> list:
        """
        Baixa múltiplos livros
        
        Args:
            keyword: Palavra-chave para busca
            max_books: Número máximo de livros para baixar
            
        Returns:
            Lista de arquivos baixados com sucesso
        """
        downloaded_files = []
        
        try:
            # Busca livros
            books = self.search_books(keyword)
            
            if not books:
                print("❌ Nenhum livro encontrado")
                return downloaded_files
            
            # Limita número de livros
            books_to_download = books[:max_books]
            
            for i, book in enumerate(books_to_download, 1):
                print(f"\n📚 Processando livro {i}/{len(books_to_download)}")
                
                book_title = book.get('title', f'Book_{i}')
                book_link = book.get('link', '')
                
                if not book_link:
                    print(f"❌ Link não encontrado para: {book_title}")
                    continue
                
                # Obtém detalhes
                book_details = self.get_book_details(book_link)
                
                if not book_details:
                    print(f"❌ Detalhes não encontrados para: {book_title}")
                    continue
                
                # Procura PDF
                pdf_url = book_details.get('pdf_url', '')
                
                if not pdf_url:
                    print(f"❌ PDF não encontrado para: {book_title}")
                    continue
                
                # Faz download
                filename = f"{book_title.replace(' ', '_')}.pdf"
                if self.download_pdf(pdf_url, filename):
                    downloaded_files.append(filename)
                
                # Pausa entre downloads
                time.sleep(2)
            
            return downloaded_files
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")
            return downloaded_files


def main():
    """Função principal para demonstração"""
    print("🚀 Ocean PDF Downloader com Python Puro")
    print("=" * 50)
    
    # Configuração
    keyword = "data science"
    
    try:
        # Inicializa downloader
        downloader = OceanPDFDownloaderPython()
        
        # Baixa o primeiro livro
        print(f"\n🎯 Baixando primeiro livro com palavra-chave: '{keyword}'")
        success = downloader.download_first_book(keyword)
        
        if success:
            print("\n✅ Download concluído com sucesso!")
        else:
            print("\n❌ Falha no download")
    
    except Exception as e:
        print(f"❌ Erro: {e}")


if __name__ == "__main__":
    main()
