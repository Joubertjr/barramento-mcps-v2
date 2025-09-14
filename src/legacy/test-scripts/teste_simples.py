#!/usr/bin/env python3
"""
Script de teste simples para verificar se as dependências estão funcionando
"""

import sys
import requests
from bs4 import BeautifulSoup

def testar_dependencias():
    """Testa se as dependências estão funcionando"""
    print("🧪 Testando dependências...")
    
    try:
        # Testa requests
        print("✅ requests importado com sucesso")
        
        # Testa BeautifulSoup
        print("✅ beautifulsoup4 importado com sucesso")
        
        # Testa conexão básica
        print("🌐 Testando conexão com o site...")
        
        # Headers mais realistas
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        response = requests.get("https://oceanofpdf.com", headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ Conexão com oceanofpdf.com bem-sucedida")
            
            # Testa parsing básico
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.find('title')
            
            if title:
                print(f"✅ Parsing HTML funcionando - Título: {title.get_text()[:50]}...")
            else:
                print("⚠️ Parsing HTML funcionando, mas título não encontrado")
                
        else:
            print(f"⚠️ Site retornou status {response.status_code}")
            
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro de conexão: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False
    
    return True

def testar_busca_simples():
    """Testa uma busca simples no site"""
    print("\n🔍 Testando busca simples...")
    
    try:
        # URL de busca
        search_url = "https://oceanofpdf.com/?s=data+science"
        
        print(f"🌐 Acessando: {search_url}")
        
        # Headers mais realistas
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        response = requests.get(search_url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Procura por resultados
            results = soup.find_all(['article', '.post', '.entry'])
            
            if results:
                print(f"✅ Encontrados {len(results)} resultados de busca")
                
                # Mostra o primeiro resultado
                first_result = results[0]
                title_elem = first_result.find(['h1', 'h2', 'h3'])
                
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    print(f"📚 Primeiro resultado: {title[:100]}...")
                    
                    # Procura link
                    link_elem = first_result.find('a', href=True)
                    if link_elem:
                        link = link_elem.get('href')
                        print(f"🔗 Link encontrado: {link[:100]}...")
                        return True
                    else:
                        print("⚠️ Link não encontrado no primeiro resultado")
                else:
                    print("⚠️ Título não encontrado no primeiro resultado")
            else:
                print("❌ Nenhum resultado de busca encontrado")
                
        else:
            print(f"❌ Erro na busca: Status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro na busca: {e}")
    
    return False

def main():
    """Função principal de teste"""
    print("🚀 Teste das Dependências - Ocean PDF Downloader")
    print("=" * 60)
    
    # Testa dependências
    if not testar_dependencias():
        print("\n❌ Teste de dependências falhou!")
        print("Execute: pip install requests beautifulsoup4 lxml python-dotenv")
        return
    
    # Testa busca simples
    if testar_busca_simples():
        print("\n✅ Todos os testes passaram!")
        print("🎯 Você pode executar: python ocean_pdf_python.py")
    else:
        print("\n⚠️ Teste de busca falhou, mas dependências estão OK")
        print("🎯 Tente executar mesmo assim: python ocean_pdf_python.py")
    
    print("\n📋 Próximos passos:")
    print("1. Para testar Python puro: python ocean_pdf_python.py")
    print("2. Para testar ScraperAI: pip install scraperai openai")
    print("3. Para exemplo interativo: python exemplo_uso.py")

if __name__ == "__main__":
    main()
