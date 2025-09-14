#!/usr/bin/env python3
"""
Script de teste final para todas as soluções
"""

import os
import sys
from pathlib import Path

def testar_ambiente():
    """Testa se o ambiente está configurado corretamente"""
    print("🧪 Testando ambiente...")
    
    # Verifica Python
    print(f"✅ Python: {sys.version}")
    
    # Verifica ambiente virtual
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Ambiente virtual ativo")
    else:
        print("⚠️ Ambiente virtual não detectado")
    
    # Verifica dependências
    dependencias = [
        'requests',
        'beautifulsoup4', 
        'lxml',
        'selenium',
        'webdriver_manager'
    ]
    
    for dep in dependencias:
        try:
            __import__(dep.replace('-', '_'))
            print(f"✅ {dep}")
        except ImportError:
            print(f"❌ {dep} não instalado")
    
    # Verifica pasta downloads
    downloads_dir = Path("downloads")
    if downloads_dir.exists():
        print("✅ Pasta downloads existe")
        arquivos = list(downloads_dir.glob("*.pdf"))
        print(f"📁 {len(arquivos)} arquivos PDF encontrados")
    else:
        print("⚠️ Pasta downloads não existe")

def menu_principal():
    """Menu principal de opções"""
    print("\n🚀 Ocean PDF Downloader - Menu de Testes")
    print("=" * 50)
    
    print("\nEscolha uma opção:")
    print("1. 🧪 Testar dependências básicas")
    print("2. 🐍 Testar solução Python pura")
    print("3. 🤖 Testar solução Selenium")
    print("4. 📊 Comparar todas as soluções")
    print("5. 🧹 Limpar arquivos de teste")
    print("6. ❌ Sair")
    
    try:
        opcao = input("\nDigite sua opção (1-6): ").strip()
        return opcao
    except KeyboardInterrupt:
        print("\n\n👋 Execução cancelada pelo usuário")
        return "6"

def testar_python_puro():
    """Testa solução Python pura"""
    print("\n🐍 Testando solução Python pura...")
    print("-" * 40)
    
    try:
        from ocean_pdf_python import OceanPDFDownloaderPython
        
        downloader = OceanPDFDownloaderPython()
        success = downloader.download_first_book("data science")
        
        if success:
            print("✅ Solução Python pura funcionou!")
        else:
            print("❌ Solução Python pura falhou")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

def testar_selenium():
    """Testa solução Selenium"""
    print("\n🤖 Testando solução Selenium...")
    print("-" * 40)
    
    try:
        from ocean_pdf_selenium import OceanPDFDownloaderSelenium
        
        # Pergunta se quer modo headless
        headless = input("Executar em modo headless? (s/N): ").lower().startswith('s')
        
        downloader = OceanPDFDownloaderSelenium(headless=headless)
        success = downloader.download_first_book("data science")
        
        if success:
            print("✅ Solução Selenium funcionou!")
        else:
            print("❌ Solução Selenium falhou")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

def testar_dependencias():
    """Testa dependências básicas"""
    print("\n🧪 Testando dependências básicas...")
    print("-" * 40)
    
    try:
        from teste_simples import testar_dependencias, testar_busca_simples
        
        if testar_dependencias():
            testar_busca_simples()
        
    except Exception as e:
        print(f"❌ Erro: {e}")

def comparar_solucoes():
    """Compara todas as soluções"""
    print("\n📊 Comparação das Soluções")
    print("=" * 50)
    
    comparacao = {
        "Python Puro": {
            "Vantagens": [
                "✅ Gratuito (sem API keys)",
                "✅ Rápido",
                "✅ Controle total",
                "✅ Poucas dependências"
            ],
            "Desvantagens": [
                "❌ Pode ser bloqueado por anti-bot",
                "❌ Requer manutenção manual",
                "❌ Menos robusto"
            ],
            "Status": "⚠️ Funciona parcialmente (site tem proteções)"
        },
        "Selenium": {
            "Vantagens": [
                "✅ Simula navegador real",
                "✅ Contorna proteções anti-bot",
                "✅ Mais robusto",
                "✅ Controle total"
            ],
            "Desvantagens": [
                "❌ Mais lento",
                "❌ Requer Chrome/Chromium",
                "❌ Mais recursos do sistema"
            ],
            "Status": "✅ Recomendado para este site"
        },
        "ScraperAI": {
            "Vantagens": [
                "✅ Detecção automática via IA",
                "✅ Menos código",
                "✅ Muito robusto",
                "✅ Fácil de usar"
            ],
            "Desvantagens": [
                "❌ Requer API key OpenAI ($$$)",
                "❌ Mais lento (chamadas IA)",
                "❌ Dependência externa"
            ],
            "Status": "💡 Ideal se tiver orçamento para IA"
        }
    }
    
    for solucao, info in comparacao.items():
        print(f"\n{solucao}:")
        print(f"Status: {info['Status']}")
        print("Vantagens:")
        for vantagem in info["Vantagens"]:
            print(f"  {vantagem}")
        print("Desvantagens:")
        for desvantagem in info["Desvantagens"]:
            print(f"  {desvantagem}")

def limpar_arquivos():
    """Limpa arquivos de teste"""
    print("\n🧹 Limpando arquivos de teste...")
    
    try:
        downloads_dir = Path("downloads")
        if downloads_dir.exists():
            arquivos = list(downloads_dir.glob("*.pdf"))
            for arquivo in arquivos:
                arquivo.unlink()
                print(f"🗑️ Removido: {arquivo.name}")
            
            print(f"✅ {len(arquivos)} arquivos removidos")
        else:
            print("ℹ️ Pasta downloads não existe")
        
        # Remove arquivos de debug
        debug_files = ["debug_page.html"]
        for arquivo in debug_files:
            if Path(arquivo).exists():
                Path(arquivo).unlink()
                print(f"🗑️ Removido: {arquivo}")
        
    except Exception as e:
        print(f"❌ Erro ao limpar: {e}")

def main():
    """Função principal"""
    print("🚀 Ocean PDF Downloader - Teste Final")
    print("=" * 50)
    
    # Testa ambiente
    testar_ambiente()
    
    while True:
        opcao = menu_principal()
        
        if opcao == "1":
            testar_dependencias()
        elif opcao == "2":
            testar_python_puro()
        elif opcao == "3":
            testar_selenium()
        elif opcao == "4":
            comparar_solucoes()
        elif opcao == "5":
            limpar_arquivos()
        elif opcao == "6":
            print("\n👋 Até logo!")
            break
        else:
            print("❌ Opção inválida")
        
        input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    main()
