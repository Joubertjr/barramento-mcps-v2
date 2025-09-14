#!/usr/bin/env python3
"""
Teste simples do PDF Processor sem dependências externas
"""

import PyPDF2
import sys
from pathlib import Path

def test_pdf_processing():
    """Teste básico de processamento de PDF"""
    
    print("🧪 Testando PDF Processor...")
    
    # Caminho para um PDF de teste
    pdf_path = Path("../../_download/verificados/Data_Science_for_Dummies_-_Lillian_Pierson.pdf")
    
    if not pdf_path.exists():
        print(f"❌ PDF não encontrado: {pdf_path}")
        return False
    
    try:
        print(f"📄 Processando: {pdf_path.name}")
        print(f"📊 Tamanho: {pdf_path.stat().st_size / (1024*1024):.1f} MB")
        
        # Extrair texto com PyPDF2
        with open(pdf_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Metadados
            metadata = pdf_reader.metadata
            print(f"📋 Metadados:")
            if metadata:
                print(f"  Título: {metadata.get('/Title', 'N/A')}")
                print(f"  Autor: {metadata.get('/Author', 'N/A')}")
                print(f"  Criador: {metadata.get('/Creator', 'N/A')}")
            else:
                print("  Metadados não disponíveis")
            
            # Informações do PDF
            page_count = len(pdf_reader.pages)
            print(f"📄 Páginas: {page_count}")
            
            # Extrair texto das primeiras páginas
            text_content = ""
            pages_to_read = min(3, page_count)  # Ler apenas 3 páginas
            
            for i in range(pages_to_read):
                page = pdf_reader.pages[i]
                page_text = page.extract_text()
                text_content += page_text + "\n"
            
            print(f"📝 Texto extraído: {len(text_content)} caracteres")
            
            # Análise básica do conteúdo
            text_lower = text_content.lower()
            
            # Buscar tópicos de Data Science
            data_science_keywords = [
                'data science', 'machine learning', 'python', 'statistics',
                'analytics', 'big data', 'artificial intelligence', 'deep learning'
            ]
            
            found_keywords = []
            for keyword in data_science_keywords:
                if keyword in text_lower:
                    found_keywords.append(keyword)
            
            print(f"🔍 Tópicos encontrados: {found_keywords}")
            
            # Buscar linguagens de programação
            programming_languages = ['python', 'r', 'sql', 'java', 'javascript']
            found_languages = []
            for lang in programming_languages:
                if lang in text_lower:
                    found_languages.append(lang)
            
            print(f"💻 Linguagens mencionadas: {found_languages}")
            
            # Buscar ferramentas
            tools = ['pandas', 'numpy', 'tensorflow', 'scikit-learn', 'matplotlib']
            found_tools = []
            for tool in tools:
                if tool in text_lower:
                    found_tools.append(tool)
            
            print(f"🛠️ Ferramentas mencionadas: {found_tools}")
            
            print("✅ Processamento concluído com sucesso!")
            return True
            
    except Exception as e:
        print(f"❌ Erro no processamento: {e}")
        return False

if __name__ == "__main__":
    success = test_pdf_processing()
    sys.exit(0 if success else 1)
