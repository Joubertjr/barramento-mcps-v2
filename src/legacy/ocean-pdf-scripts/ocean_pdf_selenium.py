#!/usr/bin/env python3
"""
Script usando Selenium para automatizar download de PDFs do Ocean of PDF
Esta versão usa Selenium para simular um navegador real
"""

import time
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import requests


class OceanPDFDownloaderSelenium:
    """Classe para automatizar download de PDFs usando Selenium"""
    
    def __init__(self, headless: bool = False):
        """
        Inicializa o downloader com Selenium
        
        Args:
            headless: Se True, executa o navegador em modo headless
        """
        self.base_url = "https://oceanofpdf.com"
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
        
        # Configura Chrome
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument("--headless")
        
        # Configurações para simular navegador real
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # User agent realista
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Configura diretório de download
        prefs = {
            "download.default_directory": str(self.download_dir.absolute()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "download.extensions_to_open": "",
            "download.open_pdf_in_system_reader": False,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Inicializa driver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Remove propriedades que indicam automação
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        self.wait = WebDriverWait(self.driver, 10)
    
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
            # Navega para página de busca
            self.driver.get(search_url)
            time.sleep(3)  # Aguarda carregamento
            
            # Aguarda resultados carregarem
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
            
            # Encontra artigos
            articles = self.driver.find_elements(By.TAG_NAME, "article")
            
            if not articles:
                print("❌ Nenhum resultado encontrado")
                return []
            
            print(f"📄 Encontrados {len(articles)} artigos")
            
            # Extrai dados dos livros
            books = []
            for article in articles[:10]:  # Limita a 10 resultados
                try:
                    # Procura título e link
                    title_elem = article.find_element(By.TAG_NAME, "h2")
                    link_elem = title_elem.find_element(By.TAG_NAME, "a")
                    
                    title = link_elem.text.strip()
                    link = link_elem.get_attribute("href")
                    
                    if title and link:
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
            # Navega para página do livro
            self.driver.get(book_url)
            time.sleep(3)
            
            # Extrai título
            title = ""
            try:
                title_elem = self.driver.find_element(By.TAG_NAME, "h1")
                title = title_elem.text.strip()
            except:
                title = self.driver.title
            
            # Procura formulário de download
            download_form = None
            try:
                form = self.driver.find_element(By.CSS_SELECTOR, 'form[action*="Fetching_Resource.php"]')
                
                # Extrai campos hidden
                hidden_inputs = form.find_elements(By.CSS_SELECTOR, 'input[type="hidden"]')
                
                form_data = {}
                for input_elem in hidden_inputs:
                    name = input_elem.get_attribute("name")
                    value = input_elem.get_attribute("value")
                    if name and value:
                        form_data[name] = value
                
                if form_data:
                    action = form.get_attribute("action")
                    download_form = {
                        'action': action,
                        'data': form_data
                    }
            
            except Exception as e:
                print(f"⚠️ Formulário não encontrado: {e}")
            
            return {
                'title': title,
                'download_form': download_form
            }
            
        except Exception as e:
            print(f"❌ Erro ao obter detalhes: {e}")
            return {}
    
    def download_pdf_via_button(self, filename: str) -> bool:
        """
        Faz download do PDF clicando no botão de imagem
        
        Args:
            filename: Nome do arquivo para salvar
            
        Returns:
            True se download foi bem-sucedido
        """
        try:
            print(f"⬇️ Baixando PDF clicando no botão: {filename}")
            
            # Procura pela imagem do botão PDF
            button_selectors = [
                'img[src*="pdf-button.jpg"]',
                'input[src*="pdf-button.jpg"]',
                'img[alt*="pdf"]',
                'input[alt*="pdf"]',
                'img[src*="pdf"]',
                'input[src*="pdf"]'
            ]
            
            download_button = None
            for selector in button_selectors:
                try:
                    download_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"🔍 Botão encontrado com seletor: {selector}")
                    break
                except:
                    continue
            
            if not download_button:
                print("❌ Botão de download não encontrado")
                return False
            
            # Salva arquivos existentes para comparação
            files_before = set(self.download_dir.glob("*.pdf"))
            print(f"📁 Arquivos antes: {len(files_before)}")
            
            # Clica no botão
            print("🖱️ Clicando no botão de download...")
            download_button.click()
            
            # Aguarda a página Fetching_Resource.php carregar
            print("⏳ Aguardando página Fetching_Resource.php carregar...")
            time.sleep(5)
            
            # Verifica se estamos na página correta
            current_url = self.driver.current_url
            print(f"🔗 URL atual: {current_url}")
            
            if "Fetching_Resource.php" in current_url:
                print("✅ Página Fetching_Resource.php carregada")
                print("⏳ Aguardando download começar automaticamente...")
                
                # Aguarda o download começar - pode demorar até 30 segundos
                max_wait_time = 30
                wait_interval = 2
                waited_time = 0
                
                while waited_time < max_wait_time:
                    # Verifica se novo arquivo foi baixado
                    files_after = set(self.download_dir.glob("*.pdf"))
                    new_files = files_after - files_before
                    
                    if new_files:
                        print(f"🎉 Download detectado! {len(new_files)} arquivo(s) novo(s)")
                        break
                    
                    print(f"⏳ Aguardando download... ({waited_time}s/{max_wait_time}s)")
                    time.sleep(wait_interval)
                    waited_time += wait_interval
                
                # Verifica se novo arquivo foi baixado
                files_after = set(self.download_dir.glob("*.pdf"))
                new_files = files_after - files_before
                
                print(f"📁 Arquivos depois: {len(files_after)}")
                print(f"📁 Novos arquivos: {len(new_files)}")
                
                if new_files:
                    new_file = list(new_files)[0]
                    print(f"📄 Novo arquivo: {new_file.name}")
                    
                    # Aguarda o arquivo ser completamente baixado
                    print("⏳ Aguardando arquivo ser completamente baixado...")
                    time.sleep(5)
                    
                    # Renomeia para o nome desejado
                    final_path = self.download_dir / filename
                    if new_file != final_path:
                        new_file.rename(final_path)
                        print(f"📝 Arquivo renomeado para: {final_path.name}")
                    
                    file_size = final_path.stat().st_size
                    print(f"✅ PDF salvo em: {final_path} ({file_size} bytes)")
                    return True
                else:
                    print("❌ Nenhum arquivo foi baixado após aguardar")
                    return False
            else:
                print(f"⚠️ Não estamos na página esperada. URL: {current_url}")
                return False
            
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
            
            # 4. Faz download clicando no botão
            print("🔍 Procurando botão de download na página...")
            
            # 5. Faz download clicando no botão
            filename = f"{book_title.replace(' ', '_')}.pdf"
            success = self.download_pdf_via_button(filename)
            
            return success
            
        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")
            return False
        
        finally:
            # Fecha o navegador
            self.driver.quit()


def main():
    """Função principal para demonstração"""
    print("🚀 Ocean PDF Downloader com Selenium")
    print("=" * 50)
    
    # Configuração
    keyword = "data science"
    
    try:
        # Inicializa downloader
        downloader = OceanPDFDownloaderSelenium(headless=False)  # Mostra navegador
        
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
