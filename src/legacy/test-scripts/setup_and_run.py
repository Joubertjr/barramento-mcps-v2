#!/usr/bin/env python3
"""
Script de instalação e execução para Ocean PDF Downloader
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Instala as dependências necessárias"""
    print("🔧 Instalando dependências...")
    
    requirements = [
        "crawl4ai",
        "aiohttp", 
        "aiofiles",
        "beautifulsoup4"
    ]
    
    for req in requirements:
        try:
            print(f"📦 Instalando {req}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", req])
            print(f"✅ {req} instalado com sucesso!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao instalar {req}: {e}")
            return False
    
    return True

def setup_crawl4ai():
    """Configura o Crawl4AI"""
    print("🚀 Configurando Crawl4AI...")
    
    try:
        # Executar setup do Crawl4AI
        subprocess.check_call([sys.executable, "-m", "crawl4ai.install", "post_install"])
        print("✅ Crawl4AI configurado com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao configurar Crawl4AI: {e}")
        print("💡 Tentando instalação manual do Playwright...")
        try:
            subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
            print("✅ Playwright instalado manualmente!")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"❌ Erro na instalação manual: {e2}")
            return False

def test_installation():
    """Testa se a instalação funcionou"""
    print("🧪 Testando instalação...")
    
    try:
        import crawl4ai
        import aiohttp
        import aiofiles
        from bs4 import BeautifulSoup
        print("✅ Todas as dependências importadas com sucesso!")
        return True
    except ImportError as e:
        print(f"❌ Erro na importação: {e}")
        return False

def run_downloader():
    """Executa o downloader"""
    print("🎯 Executando Ocean PDF Downloader...")
    
    try:
        # Importar e executar o downloader
        import asyncio
        from ocean_pdf_simple import download_ocean_pdf
        
        async def main():
            print("🔍 Buscando livro sobre 'data science'...")
            result = await download_ocean_pdf("data science")
            
            if result:
                print(f"🎉 Sucesso! Arquivo salvo em: {result}")
            else:
                print("❌ Falha no download")
        
        asyncio.run(main())
        
    except Exception as e:
        print(f"❌ Erro durante execução: {e}")
        return False
    
    return True

def main():
    """Função principal"""
    print("🌊 Ocean PDF Downloader - Setup e Execução")
    print("=" * 50)
    
    # 1. Instalar dependências
    if not install_requirements():
        print("❌ Falha na instalação das dependências")
        return
    
    print("\n" + "=" * 50)
    
    # 2. Configurar Crawl4AI
    if not setup_crawl4ai():
        print("❌ Falha na configuração do Crawl4AI")
        return
    
    print("\n" + "=" * 50)
    
    # 3. Testar instalação
    if not test_installation():
        print("❌ Falha no teste de instalação")
        return
    
    print("\n" + "=" * 50)
    
    # 4. Executar downloader
    if not run_downloader():
        print("❌ Falha na execução")
        return
    
    print("\n🎉 Tudo concluído com sucesso!")

if __name__ == "__main__":
    main()
