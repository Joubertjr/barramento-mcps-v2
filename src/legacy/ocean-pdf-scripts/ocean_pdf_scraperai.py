#!/usr/bin/env python3
"""
ScraperAI para automatizar download de PDFs do Ocean of PDF
Autor: Assistente IA
Data: 2024
"""

import os
import time
import requests
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv

from scraperai.models import (
    ScraperConfig, 
    WebpageType, 
    Pagination, 
    CatalogItem, 
    WebpageFields,
    StaticField
)
from scraperai import ParserAI, Scraper
from scraperai.crawlers import SeleniumCrawler


class OceanPDFDownloader:
    """Classe para automatizar download de PDFs do Ocean of PDF usando ScraperAI"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Inicializa o downloader
        
        Args:
            openai_api_key: Chave da API OpenAI (opcional, pode usar .env)
        """
        # Carrega variáveis de ambiente
        load_dotenv()
        
        # Configura API key
        if openai_api_key is None:
            openai_api_key = os.getenv('OPENAI_API_KEY')
        
        if openai_api_key is None:
            raise ValueError("OpenAI API key é obrigatória. Configure OPENAI_API_KEY no .env ou passe como parâmetro")
        
        # Inicializa componentes ScraperAI
        self.parser = ParserAI(openai_api_key=openai_api_key)
        self.crawler = SeleniumCrawler()
        
        # URL base do site
        self.base_url = "https://oceanofpdf.com"
        
        # Diretório para downloads
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
    
    def search_books(self, keyword: str) -> List[dict]:
        """
        Busca livros por palavra-chave
        
        Args:
            keyword: Palavra-chave para busca
            
        Returns:
            Lista de livros encontrados
        """
        print(f"🔍 Buscando livros com a palavra-chave: '{keyword}'")
        
        # URL de busca
        search_url = f"{self.base_url}/?s={keyword.replace(' ', '+')}"
        
        # Navega para a página de busca
        self.crawler.get(search_url)
        time.sleep(3)  # Aguarda carregamento
        
        # Detecta automaticamente a estrutura da página
        page_type = self.parser.detect_page_type(page_source=self.crawler.page_source)
        print(f"📄 Tipo de página detectado: {page_type}")
        
        if page_type == WebpageType.CATALOG:
            # Detecta itens do catálogo (livros)
            catalog_item = self.parser.detect_catalog_item(
                page_source=self.crawler.page_source,
                website_url=search_url
            )
            
            if catalog_item:
                print(f"📚 Item de catálogo detectado: {catalog_item.card_xpath}")
                
                # Configura scraper para extrair dados dos livros
                config = ScraperConfig(
                    start_url=search_url,
                    page_type=WebpageType.CATALOG,
                    pagination=Pagination(type='none'),  # Sem paginação por enquanto
                    catalog_item=catalog_item,
                    open_nested_pages=False,
                    fields=WebpageFields(
                        static_fields=[
                            StaticField(
                                field_name="title",
                                field_xpath=".//h2//a/text()",
                                extract_mode="text"
                            ),
                            StaticField(
                                field_name="link",
                                field_xpath=".//h2//a/@href",
                                extract_mode="href"
                            )
                        ],
                        dynamic_fields=[]
                    ),
                    max_pages=1,
                    max_rows=10  # Limita a 10 resultados
                )
                
                # Executa scraping
                scraper = Scraper(config, self.crawler)
                books = list(scraper.scrape())
                
                print(f"✅ Encontrados {len(books)} livros")
                return books
        
        return []
    
    def get_book_details(self, book_url: str) -> Optional[dict]:
        """
        Obtém detalhes de um livro específico
        
        Args:
            book_url: URL da página do livro
            
        Returns:
            Dados do livro ou None se não encontrado
        """
        print(f"📖 Acessando página do livro: {book_url}")
        
        # Navega para a página do livro
        self.crawler.get(book_url)
        time.sleep(3)
        
        # Detecta tipo de página
        page_type = self.parser.detect_page_type(page_source=self.crawler.page_source)
        
        if page_type == WebpageType.DETAILS:
            # Extrai campos da página de detalhes
            fields = WebpageFields(
                static_fields=[
                    StaticField(
                        field_name="title",
                        field_xpath="//h1/text()",
                        extract_mode="text"
                    ),
                    StaticField(
                        field_name="pdf_link",
                        field_xpath="//a[contains(@href, '.pdf') or contains(text(), 'PDF') or contains(text(), 'Download')]/@href",
                        extract_mode="href"
                    ),
                    StaticField(
                        field_name="pdf_text",
                        field_xpath="//a[contains(@href, '.pdf') or contains(text(), 'PDF') or contains(text(), 'Download')]/text()",
                        extract_mode="text"
                    )
                ],
                dynamic_fields=[]
            )
            
            # Configura scraper para página de detalhes
            config = ScraperConfig(
                start_url=book_url,
                page_type=WebpageType.DETAILS,
                pagination=Pagination(type='none'),
                catalog_item=None,
                open_nested_pages=False,
                fields=fields,
                max_pages=1,
                max_rows=1
            )
            
            # Executa scraping
            scraper = Scraper(config, self.crawler)
            results = list(scraper.scrape())
            
            if results:
                return results[0]
        
        return None
    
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
            response = requests.get(pdf_url, stream=True)
            response.raise_for_status()
            
            # Salva o arquivo
            filepath = self.download_dir / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ PDF salvo em: {filepath}")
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
            
            # 4. Procura link do PDF
            pdf_url = book_details.get('pdf_link', '')
            pdf_text = book_details.get('pdf_text', '')
            
            print(f"🔍 PDF encontrado: {pdf_text}")
            print(f"🔗 URL do PDF: {pdf_url}")
            
            if not pdf_url:
                print("❌ Link do PDF não encontrado")
                return False
            
            # 5. Faz download
            filename = f"{book_title.replace(' ', '_')}.pdf"
            success = self.download_pdf(pdf_url, filename)
            
            return success
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")
            return False
        
        finally:
            # Fecha o navegador
            self.crawler.driver.quit()
    
    def download_multiple_books(self, keyword: str, max_books: int = 5) -> List[str]:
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
                pdf_url = book_details.get('pdf_link', '')
                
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
        
        finally:
            # Fecha o navegador
            self.crawler.driver.quit()


def main():
    """Função principal para demonstração"""
    print("🚀 Ocean PDF Downloader com ScraperAI")
    print("=" * 50)
    
    # Configuração
    keyword = "data science"
    
    try:
        # Inicializa downloader
        downloader = OceanPDFDownloader()
        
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
