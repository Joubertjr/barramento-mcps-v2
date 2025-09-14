#!/usr/bin/env python3
"""
Teste simples da API OpenAI
"""

import json
from openai import OpenAI

def testar_openai():
    """Testa se a API OpenAI está funcionando"""
    
    api_key = "YOUR_OPENAI_API_KEY_HERE"
    
    try:
        client = OpenAI(api_key=api_key)
        
        print("🧪 Testando API OpenAI...")
        
        # Teste simples
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Você é um assistente útil."},
                {"role": "user", "content": "Olá! Responda apenas 'API funcionando' se você conseguir me ouvir."}
            ],
            max_tokens=50
        )
        
        resposta = response.choices[0].message.content
        print(f"✅ Resposta da API: {resposta}")
        
        # Teste de extração de dados
        print("\n🔍 Testando extração de dados...")
        
        html_exemplo = """
        <html>
        <body>
            <article>
                <h2><a href="/book1">Data Science Book</a></h2>
            </article>
            <article>
                <h2><a href="/book2">Python Guide</a></h2>
            </article>
        </body>
        </html>
        """
        
        prompt = """
        Analise este HTML e extraia os livros encontrados.
        Retorne um JSON com a estrutura:
        {
            "books": [
                {"title": "Nome do Livro", "link": "URL do livro"}
            ]
        }
        
        HTML:
        """ + html_exemplo
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Você é um especialista em extração de dados HTML. Sempre retorne JSON válido."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500
        )
        
        resposta = response.choices[0].message.content
        print(f"✅ Resposta de extração: {resposta}")
        
        # Tenta fazer parse do JSON
        try:
            if resposta.startswith("```json"):
                resposta = resposta[7:]
            if resposta.endswith("```"):
                resposta = resposta[:-3]
            
            dados = json.loads(resposta)
            print(f"✅ JSON válido: {dados}")
            
        except json.JSONDecodeError as e:
            print(f"❌ Erro no JSON: {e}")
            print(f"Resposta bruta: {resposta}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na API: {e}")
        return False

if __name__ == "__main__":
    testar_openai()
