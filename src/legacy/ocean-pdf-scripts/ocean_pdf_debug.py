#!/usr/bin/env python3
"""
Versão DEBUG do Ocean PDF Downloader
Para diagnosticar problemas de acesso
"""

import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
import re

async def test_site_access():
    """
    Testa diferentes formas de acessar o site
    """
    print("🔍 Testando acesso ao site...")
    
    # Teste 1: Requisição HTTP simples
    print("\n1️⃣ Teste HTTP simples:")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get('https://oceanofpdf.com/') as response:
                print(f"   Status: {response.status}")
                print(f"   Headers: {dict(response.headers)}")
                if response.status == 403:
                    print("   ❌ Site bloqueia requisições HTTP diretas")
                else:
                    print("   ✅ Site acessível via HTTP")
    except Exception as e:
        print(f"   ❌ Erro HTTP: {e}")
    
    # Teste 2: Com User-Agent
    print("\n2️⃣ Teste com User-Agent:")
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get('https://oceanofpdf.com/') as response:
                print(f"   Status: {response.status}")
                if response.status == 403:
                    print("   ❌ Site ainda bloqueia mesmo com User-Agent")
                else:
                    print("   ✅ Site acessível com User-Agent")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # Teste 3: Crawl4AI básico
    print("\n3️⃣ Teste Crawl4AI básico:")
    try:
        browser_config = BrowserConfig(
            headless=True,
            verbose=False
        )
        
        run_config = CrawlerRunConfig(
            cache_mode="bypass",
            wait_for="load",  # Mais básico
            wait_for_timeout=10000
        )
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun("https://oceanofpdf.com/", config=run_config)
            if result.success:
                print("   ✅ Crawl4AI consegue acessar o site")
                print(f"   Título: {result.title}")
                print(f"   Tamanho HTML: {len(result.html)} caracteres")
            else:
                print("   ❌ Crawl4AI não consegue acessar o site")
    except Exception as e:
        print(f"   ❌ Erro Crawl4AI: {e}")

async def download_ocean_pdf_debug(keyword="data science", download_dir="./downloads"):
    """
    Versão com debug completo
    """
    
    # Primeiro, testar acesso
    await test_site_access()
    
    print(f"\n🔍 Tentando buscar '{keyword}'...")
    
    # Criar diretório de download
    download_path = Path(download_dir)
    download_path.mkdir(exist_ok=True)
    
    # Configuração mais básica possível
    browser_config = BrowserConfig(
        headless=False,  # Modo visível para debug
        verbose=True,
        page_timeout=60000
    )
    
    # URL de busca
    search_url = f"https://oceanofpdf.com/?s={keyword.replace(' ', '+')}"
    print(f"🔗 URL de busca: {search_url}")
    
    # Configuração mínima
    run_config = CrawlerRunConfig(
        cache_mode="bypass",
        wait_for="load",
        wait_for_timeout=15000
    )
    
    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            print("📡 Tentando acessar página de busca...")
            result = await crawler.arun(search_url, config=run_config)
            
            if result.success:
                print("✅ Página carregada com sucesso!")
                print(f"📄 Título: {result.title}")
                print(f"📏 Tamanho HTML: {len(result.html)} caracteres")
                
                # Salvar HTML para análise
                debug_file = download_path / "debug_page.html"
                async with aiofiles.open(debug_file, 'w', encoding='utf-8') as f:
                    await f.write(result.html)
                print(f"💾 HTML salvo em: {debug_file}")
                
                # Tentar extrair links
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(result.html, 'html.parser')
                
                # Mostrar estrutura da página
                print("\n📋 Estrutura da página:")
                for tag in soup.find_all(['h1', 'h2', 'h3', 'title']):
                    print(f"   {tag.name}: {tag.get_text().strip()[:50]}...")
                
                # Procurar links
                links = soup.find_all('a', href=True)
                print(f"\n🔗 Total de links encontrados: {len(links)}")
                
                book_links = []
                for link in links[:10]:  # Primeiros 10 links
                    href = link.get('href')
                    text = link.get_text().strip()
                    print(f"   Link: {text[:30]}... -> {href}")
                    
                    if (href and 
                        'oceanofpdf.com' in href and 
                        '/?s=' not in href and 
                        '#' not in href and
                        text and
                        len(text) > 10):
                        book_links.append((href, text))
                
                if book_links:
                    print(f"\n📚 Livros encontrados: {len(book_links)}")
                    for i, (url, title) in enumerate(book_links[:3]):
                        print(f"   {i+1}. {title}")
                    
                    return True
                else:
                    print("❌ Nenhum livro encontrado")
                    return False
            else:
                print("❌ Falha ao carregar página")
                return False
                
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

async def main():
    """
    Função principal de debug
    """
    print("🌊 Ocean PDF Downloader - Modo Debug")
    print("=" * 50)
    
    success = await download_ocean_pdf_debug("data science")
    
    if success:
        print("\n🎉 Teste bem-sucedido! O site está acessível.")
    else:
        print("\n❌ Teste falhou. O site pode estar bloqueando acesso automatizado.")

if __name__ == "__main__":
    asyncio.run(main())
