#!/usr/bin/env python3
"""
Exemplo de uso das duas abordagens para download de PDFs
"""

import os
from pathlib import Path

def exemplo_scraperai():
    """Exemplo usando ScraperAI"""
    print("🤖 Exemplo com ScraperAI")
    print("-" * 30)
    
    try:
        from ocean_pdf_scraperai import OceanPDFDownloader
        
        # Verifica se tem API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("❌ OPENAI_API_KEY não configurada")
            print("Configure com: export OPENAI_API_KEY='sua_chave'")
            return
        
        # Inicializa downloader
        downloader = OceanPDFDownloader(api_key)
        
        # Baixa primeiro livro
        keyword = "data science"
        print(f"🔍 Buscando: {keyword}")
        
        success = downloader.download_first_book(keyword)
        
        if success:
            print("✅ Download concluído com ScraperAI!")
        else:
            print("❌ Falha no download com ScraperAI")
    
    except ImportError:
        print("❌ ScraperAI não instalado")
        print("Instale com: pip install scraperai openai")
    except Exception as e:
        print(f"❌ Erro: {e}")


def exemplo_python_puro():
    """Exemplo usando Python puro"""
    print("\n🐍 Exemplo com Python Puro")
    print("-" * 30)
    
    try:
        from ocean_pdf_python import OceanPDFDownloaderPython
        
        # Inicializa downloader
        downloader = OceanPDFDownloaderPython()
        
        # Baixa primeiro livro
        keyword = "data science"
        print(f"🔍 Buscando: {keyword}")
        
        success = downloader.download_first_book(keyword)
        
        if success:
            print("✅ Download concluído com Python puro!")
        else:
            print("❌ Falha no download com Python puro")
    
    except ImportError as e:
        print(f"❌ Dependências não instaladas: {e}")
        print("Instale com: pip install requests beautifulsoup4 lxml")
    except Exception as e:
        print(f"❌ Erro: {e}")


def comparar_abordagens():
    """Compara as duas abordagens"""
    print("\n📊 Comparação das Abordagens")
    print("=" * 50)
    
    comparacao = {
        "ScraperAI": {
            "Vantagens": [
                "✅ Detecção automática via IA",
                "✅ Menos código para manter",
                "✅ Mais robusto a mudanças",
                "✅ Fácil para iniciantes"
            ],
            "Desvantagens": [
                "❌ Requer API key OpenAI ($$$)",
                "❌ Mais lento (chamadas IA)",
                "❌ Dependência externa"
            ]
        },
        "Python Puro": {
            "Vantagens": [
                "✅ Gratuito",
                "✅ Controle total",
                "✅ Mais rápido",
                "✅ Transparente"
            ],
            "Desvantagens": [
                "❌ Mais código para manter",
                "❌ Pode quebrar com mudanças no site",
                "❌ Requer conhecimento de HTML/CSS"
            ]
        }
    }
    
    for abordagem, pontos in comparacao.items():
        print(f"\n{abordagem}:")
        print("Vantagens:")
        for vantagem in pontos["Vantagens"]:
            print(f"  {vantagem}")
        print("Desvantagens:")
        for desvantagem in pontos["Desvantagens"]:
            print(f"  {desvantagem}")


def main():
    """Função principal"""
    print("🚀 Ocean PDF Downloader - Exemplos")
    print("=" * 50)
    
    # Verifica se pasta downloads existe
    downloads_dir = Path("downloads")
    if not downloads_dir.exists():
        downloads_dir.mkdir()
        print("📁 Pasta 'downloads' criada")
    
    # Menu de opções
    print("\nEscolha uma opção:")
    print("1. Testar ScraperAI")
    print("2. Testar Python Puro")
    print("3. Comparar abordagens")
    print("4. Executar ambos")
    
    try:
        opcao = input("\nDigite sua opção (1-4): ").strip()
        
        if opcao == "1":
            exemplo_scraperai()
        elif opcao == "2":
            exemplo_python_puro()
        elif opcao == "3":
            comparar_abordagens()
        elif opcao == "4":
            exemplo_scraperai()
            exemplo_python_puro()
        else:
            print("❌ Opção inválida")
    
    except KeyboardInterrupt:
        print("\n\n👋 Execução cancelada pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")


if __name__ == "__main__":
    main()
