#!/usr/bin/env python3
"""
Teste completo de todas as soluções
"""

import os
import sys
from pathlib import Path

def testar_todas_solucoes():
    """Testa todas as soluções disponíveis"""
    
    print("🚀 Teste Completo - Ocean PDF Downloader")
    print("=" * 60)
    
    # API key
    api_key = "YOUR_OPENAI_API_KEY_HERE"
    
    # 1. Teste Python Puro
    print("\n🐍 1. Testando Solução Python Pura")
    print("-" * 40)
    try:
        from ocean_pdf_python import OceanPDFDownloaderPython
        
        downloader = OceanPDFDownloaderPython()
        success = downloader.download_first_book("data science")
        
        if success:
            print("✅ Python Puro: SUCESSO")
        else:
            print("❌ Python Puro: FALHOU")
            
    except Exception as e:
        print(f"❌ Python Puro: ERRO - {e}")
    
    # 2. Teste Selenium
    print("\n🤖 2. Testando Solução Selenium")
    print("-" * 40)
    try:
        from ocean_pdf_selenium import OceanPDFDownloaderSelenium
        
        # Pergunta se quer modo headless
        headless = input("Executar Selenium em modo headless? (s/N): ").lower().startswith('s')
        
        downloader = OceanPDFDownloaderSelenium(headless=headless)
        success = downloader.download_first_book("data science")
        
        if success:
            print("✅ Selenium: SUCESSO")
        else:
            print("❌ Selenium: FALHOU")
            
    except Exception as e:
        print(f"❌ Selenium: ERRO - {e}")
    
    # 3. Teste OpenAI
    print("\n🧠 3. Testando Solução OpenAI")
    print("-" * 40)
    try:
        from ocean_pdf_openai import OceanPDFDownloaderOpenAI
        
        downloader = OceanPDFDownloaderOpenAI(api_key)
        success = downloader.download_first_book("data science")
        
        if success:
            print("✅ OpenAI: SUCESSO")
        else:
            print("❌ OpenAI: FALHOU")
            
    except Exception as e:
        print(f"❌ OpenAI: ERRO - {e}")
    
    # 4. Resumo dos resultados
    print("\n📊 RESUMO DOS RESULTADOS")
    print("=" * 60)
    
    # Verifica arquivos baixados
    downloads_dir = Path("downloads")
    if downloads_dir.exists():
        arquivos = list(downloads_dir.glob("*.pdf"))
        print(f"📁 Arquivos baixados: {len(arquivos)}")
        
        for arquivo in arquivos:
            tamanho = arquivo.stat().st_size
            print(f"  📄 {arquivo.name} ({tamanho} bytes)")
    
    print("\n🎯 RECOMENDAÇÕES:")
    print("1. 🥇 Selenium: Melhor para sites com proteções anti-bot")
    print("2. 🥈 Python Puro: Bom para sites simples")
    print("3. 🥉 OpenAI: Útil para análise de conteúdo complexo")
    
    print("\n💡 PRÓXIMOS PASSOS:")
    print("- Use Selenium para maior chance de sucesso")
    print("- Adicione delays entre downloads")
    print("- Respeite os termos do site")

def menu_principal():
    """Menu principal"""
    print("\n🚀 Ocean PDF Downloader - Teste Completo")
    print("=" * 50)
    
    print("\nEscolha uma opção:")
    print("1. 🧪 Testar todas as soluções")
    print("2. 🐍 Testar apenas Python puro")
    print("3. 🤖 Testar apenas Selenium")
    print("4. 🧠 Testar apenas OpenAI")
    print("5. 📊 Ver arquivos baixados")
    print("6. 🧹 Limpar arquivos")
    print("7. ❌ Sair")
    
    try:
        opcao = input("\nDigite sua opção (1-7): ").strip()
        return opcao
    except KeyboardInterrupt:
        print("\n\n👋 Execução cancelada pelo usuário")
        return "7"

def ver_arquivos():
    """Mostra arquivos baixados"""
    print("\n📁 Arquivos Baixados")
    print("-" * 30)
    
    downloads_dir = Path("downloads")
    if downloads_dir.exists():
        arquivos = list(downloads_dir.glob("*.pdf"))
        
        if arquivos:
            for arquivo in arquivos:
                tamanho = arquivo.stat().st_size
                print(f"📄 {arquivo.name} ({tamanho} bytes)")
        else:
            print("ℹ️ Nenhum arquivo PDF encontrado")
    else:
        print("ℹ️ Pasta downloads não existe")

def limpar_arquivos():
    """Limpa arquivos baixados"""
    print("\n🧹 Limpando arquivos...")
    
    downloads_dir = Path("downloads")
    if downloads_dir.exists():
        arquivos = list(downloads_dir.glob("*.pdf"))
        
        for arquivo in arquivos:
            arquivo.unlink()
            print(f"🗑️ Removido: {arquivo.name}")
        
        print(f"✅ {len(arquivos)} arquivos removidos")
    else:
        print("ℹ️ Pasta downloads não existe")

def main():
    """Função principal"""
    
    while True:
        opcao = menu_principal()
        
        if opcao == "1":
            testar_todas_solucoes()
        elif opcao == "2":
            print("\n🐍 Testando Python Puro...")
            try:
                from ocean_pdf_python import OceanPDFDownloaderPython
                downloader = OceanPDFDownloaderPython()
                success = downloader.download_first_book("data science")
                print("✅ Sucesso!" if success else "❌ Falhou!")
            except Exception as e:
                print(f"❌ Erro: {e}")
        elif opcao == "3":
            print("\n🤖 Testando Selenium...")
            try:
                from ocean_pdf_selenium import OceanPDFDownloaderSelenium
                headless = input("Modo headless? (s/N): ").lower().startswith('s')
                downloader = OceanPDFDownloaderSelenium(headless=headless)
                success = downloader.download_first_book("data science")
                print("✅ Sucesso!" if success else "❌ Falhou!")
            except Exception as e:
                print(f"❌ Erro: {e}")
        elif opcao == "4":
            print("\n🧠 Testando OpenAI...")
            try:
                from ocean_pdf_openai import OceanPDFDownloaderOpenAI
                api_key = "YOUR_OPENAI_API_KEY_HERE"
                downloader = OceanPDFDownloaderOpenAI(api_key)
                success = downloader.download_first_book("data science")
                print("✅ Sucesso!" if success else "❌ Falhou!")
            except Exception as e:
                print(f"❌ Erro: {e}")
        elif opcao == "5":
            ver_arquivos()
        elif opcao == "6":
            limpar_arquivos()
        elif opcao == "7":
            print("\n👋 Até logo!")
            break
        else:
            print("❌ Opção inválida")
        
        if opcao != "7":
            input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    main()
