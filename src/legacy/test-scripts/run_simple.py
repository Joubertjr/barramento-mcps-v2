#!/usr/bin/env python3
"""
Execução simples do Ocean PDF Downloader
"""

import asyncio
import sys
from pathlib import Path

# Adicionar o diretório atual ao path
sys.path.append(str(Path(__file__).parent))

async def main():
    """Execução principal"""
    print("🌊 Ocean PDF Downloader")
    print("=" * 30)
    
    try:
        # Importar o downloader
        from ocean_pdf_simple import download_ocean_pdf
        
        # Perguntar palavra-chave
        keyword = input("🔍 Digite a palavra-chave para buscar (ou Enter para 'data science'): ").strip()
        if not keyword:
            keyword = "data science"
        
        print(f"🚀 Buscando livros sobre: '{keyword}'")
        print("⏳ Isso pode levar alguns minutos...")
        
        # Executar download
        result = await download_ocean_pdf(keyword)
        
        if result:
            print(f"🎉 Sucesso! Arquivo salvo em: {result}")
            print(f"📁 Tamanho do arquivo: {result.stat().st_size / 1024 / 1024:.2f} MB")
        else:
            print("❌ Falha no download")
            print("💡 Dicas:")
            print("   - Verifique sua conexão com a internet")
            print("   - Tente uma palavra-chave diferente")
            print("   - O site pode estar temporariamente indisponível")
    
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("💡 Execute primeiro: python setup_and_run.py")
    
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        print("💡 Verifique se todas as dependências estão instaladas")

if __name__ == "__main__":
    asyncio.run(main())
