#!/usr/bin/env python3
"""
Script usando OpenAI para automatizar download de PDFs do Ocean of PDF
Versão simplificada que usa OpenAI diretamente
"""

import os
import time
import json
import requests
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

from openai import OpenAI


class OceanPDFDownloaderOpenAI:
    """Classe para automatizar download de PDFs usando OpenAI"""
    
    def __init__(self, openai_api_key: str):
        """
        Inicializa o downloader com OpenAI
        
        Args:
            openai_api_key: Chave da API OpenAI
        """
        self.client = OpenAI(api_key=openai_api_key)
        self.base_url = "https://oceanofpdf.com"
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
        
        # Headers realistas
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    def analyze_page_with_ai(self, html_content: str, task: str) -> dict:
        """
        Usa OpenAI para analisar o HTML e extrair informações
        
        Args:
            html_content: Conteúdo HTML da página
            task: Tarefa específica para a IA
            
        Returns:
            Dicionário com informações extraídas
        """
        try:
            # Limita o HTML para não exceder limites de token
            html_snippet = html_content[:8000]  # Primeiros 8000 caracteres
            
            prompt = f"""
            {task}
            
            Analise o seguinte HTML e extraia as informações solicitadas. Retorne apenas um JSON válido.
            
            HTML:
            {html_snippet}
            
            Retorne um JSON com as informações encontradas.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Modelo mais barato
                messages=[
                    {"role": "system", "content": "Você é um especialista em análise de HTML e extração de dados. Sempre retorne JSON válido."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=1000
            )
            
            # Extrai JSON da resposta
            content = response.choices[0].message.content.strip()
            
            # Tenta extrair JSON da resposta
            try:
                # Remove markdown se presente
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                
                return json.loads(content)
            except json.JSONDecodeError:
                # Se não conseguir fazer parse, retorna estrutura básica
                return {"error": "Não foi possível extrair JSON", "raw_response": content}
                
        except Exception as e:
            print(f"❌ Erro na análise com IA: {e}")
            return {"error": str(e)}
    
    def search_books(self, keyword: str) -> list:
        """
        Busca livros por palavra-chave usando IA
        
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
            response = requests.get(search_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Usa IA para analisar a página
            task = """
            Analise esta página de resultados de busca do site oceanofpdf.com e encontre todos os livros listados.
            
            Procure por elementos HTML como:
            - <article> tags
            - <h1>, <h2>, <h3> com títulos de livros
            - Links <a> que levam para páginas de livros
            
            Para cada livro encontrado, extraia:
            - title: título do livro (texto do link)
            - link: URL completa do livro (href do link)
            
            IMPORTANTE: Se encontrar livros, retorne um JSON válido. Se não encontrar nenhum livro, retorne {"books": []}.
            
            Exemplo de resposta:
            {
                "books": [
                    {"title": "Data Science", "link": "https://oceanofpdf.com/authors/ivo-d-dinov/pdf-data-science-download/"},
                    {"title": "Python for Data Science", "link": "https://oceanofpdf.com/books/python-data-science/"}
                ]
            }
            """
            
            ai_result = self.analyze_page_with_ai(str(soup), task)
            
            if "books" in ai_result:
                books = ai_result["books"]
                print(f"✅ IA encontrou {len(books)} livros")
                return books
            else:
                print("⚠️ IA não conseguiu extrair livros, usando método tradicional")
                print(f"🔍 Resposta da IA: {ai_result}")
                
                # Fallback para método tradicional
                articles = soup.find_all('article')
                books = []
                
                for article in articles[:10]:
                    try:
                        title_elem = article.find(['h1', 'h2', 'h3'])
                        if title_elem:
                            link_elem = title_elem.find('a')
                            if link_elem:
                                title = link_elem.get_text(strip=True)
                                link = link_elem.get('href', '')
                                
                                if link.startswith('/'):
                                    link = urljoin(self.base_url, link)
                                
                                books.append({'title': title, 'link': link})
                    except:
                        continue
                
                print(f"✅ Método tradicional encontrou {len(books)} livros")
                return books
            
        except Exception as e:
            print(f"❌ Erro na busca: {e}")
            return []
    
    def get_book_details(self, book_url: str) -> dict:
        """
        Obtém detalhes de um livro específico usando IA
        
        Args:
            book_url: URL da página do livro
            
        Returns:
            Dicionário com dados do livro
        """
        print(f"📖 Acessando página do livro: {book_url}")
        
        try:
            # Faz requisição
            response = requests.get(book_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Usa IA para analisar a página
            task = """
            Analise esta página de livro e encontre:
            1. O título do livro
            2. O formulário de download (se existir)
            3. Links diretos para PDF (se existirem)
            
            Procure especificamente por:
            - Formulários com action contendo "Fetching_Resource.php"
            - Campos hidden com name="id" e name="filename"
            - Links diretos para arquivos .pdf
            
            Retorne um JSON com a estrutura:
            {
                "title": "Título do Livro",
                "download_form": {
                    "action": "URL do formulário",
                    "id": "valor do campo id",
                    "filename": "nome do arquivo"
                },
                "direct_pdf_links": ["URL1", "URL2"]
            }
            """
            
            ai_result = self.analyze_page_with_ai(str(soup), task)
            
            # Fallback para método tradicional se IA falhar
            if "error" in ai_result:
                print("⚠️ IA falhou, usando método tradicional")
                
                # Extrai título
                title = ""
                title_elem = soup.find('h1') or soup.find('title')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                
                # Procura formulário
                download_form = None
                forms = soup.find_all('form', {'action': re.compile(r'Fetching_Resource\.php', re.IGNORECASE)})
                
                if forms:
                    form = forms[0]
                    action = form.get('action', '')
                    hidden_inputs = form.find_all('input', {'type': 'hidden'})
                    
                    form_data = {}
                    for input_elem in hidden_inputs:
                        name = input_elem.get('name', '')
                        value = input_elem.get('value', '')
                        if name and value:
                            form_data[name] = value
                    
                    if form_data:
                        if action.startswith('/'):
                            action = urljoin(self.base_url, action)
                        elif not action.startswith('http'):
                            action = urljoin(book_url, action)
                        
                        download_form = {
                            'action': action,
                            'data': form_data
                        }
                
                return {
                    'title': title,
                    'download_form': download_form,
                    'direct_pdf_links': []
                }
            
            return ai_result
            
        except Exception as e:
            print(f"❌ Erro ao obter detalhes: {e}")
            return {}
    
    def download_pdf_via_form(self, download_form: dict, filename: str) -> bool:
        """
        Faz download do PDF via formulário
        
        Args:
            download_form: Dicionário com dados do formulário
            filename: Nome do arquivo para salvar
            
        Returns:
            True se download foi bem-sucedido
        """
        try:
            print(f"⬇️ Baixando PDF via formulário: {filename}")
            
            # Faz requisição POST
            response = requests.post(
                download_form['action'],
                data=download_form['data'],
                headers=self.headers,
                stream=True,
                timeout=30
            )
            response.raise_for_status()
            
            # Verifica se é realmente um PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not filename.lower().endswith('.pdf'):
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
            direct_links = book_details.get('direct_pdf_links', [])
            
            if download_form:
                print(f"🔍 Formulário de download encontrado:")
                print(f"  🔗 URL: {download_form['action']}")
                print(f"  📋 Dados: {download_form['data']}")
                
                # 5. Faz download via formulário
                filename = f"{book_title.replace(' ', '_')}.pdf"
                success = self.download_pdf_via_form(download_form, filename)
                
                return success
                
            elif direct_links:
                print(f"🔍 Links diretos encontrados: {len(direct_links)}")
                # Aqui você poderia implementar download direto
                print("⚠️ Download direto não implementado ainda")
                return False
                
            else:
                print("❌ Método de download não encontrado")
                return False
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")
            return False


def main():
    """Função principal para demonstração"""
    print("🚀 Ocean PDF Downloader com OpenAI")
    print("=" * 50)
    
    # API key
    api_key = "YOUR_OPENAI_API_KEY_HERE"
    
    # Configuração
    keyword = "data science"
    
    try:
        # Inicializa downloader
        downloader = OceanPDFDownloaderOpenAI(api_key)
        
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
