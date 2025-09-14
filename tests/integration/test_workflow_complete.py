#!/usr/bin/env python3
"""
Teste do Workflow Completo: Ocean PDF Scraper + PDF Processor + Análise
"""

import asyncio
import aiohttp
import json
from datetime import datetime

async def test_complete_workflow():
    """Testa workflow completo de Data Science"""
    
    print("🚀 Iniciando teste do workflow completo...")
    print("=" * 60)
    
    # 1. Testar Ocean PDF Scraper
    print("📥 1. Testando Ocean PDF Scraper...")
    
    ocean_pdf_url = "http://localhost:8094/workflow/ocean_pdf"
    download_request = {
        "keyword": "machine learning",
        "max_downloads": 3,
        "max_pages": 2
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(ocean_pdf_url, json=download_request, timeout=300) as response:
                if response.status == 200:
                    download_result = await response.json()
                    print(f"✅ Downloads realizados: {download_result['successful_downloads']}")
                    print(f"📁 Arquivos verificados: {download_result['verification']['total_files']}")
                    print(f"💾 Tamanho total: {download_result['verification']['total_size_mb']} MB")
                else:
                    print(f"❌ Erro no download: {response.status}")
                    return False
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        return False
    
    print()
    
    # 2. Testar PDF Processor
    print("📄 2. Testando PDF Processor...")
    
    pdf_processor_url = "http://localhost:8000/process/verified"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(pdf_processor_url, timeout=300) as response:
                if response.status == 200:
                    processing_result = await response.json()
                    print(f"✅ Arquivos processados: {processing_result['successful_files']}")
                    print(f"❌ Falhas: {processing_result['failed_files']}")
                    print(f"⏱️ Tempo total: {processing_result['total_processing_time']:.2f}s")
                    
                    # Mostrar alguns resultados
                    if processing_result['processed_files']:
                        print("\n📋 Exemplos de dados extraídos:")
                        for i, file_result in enumerate(processing_result['processed_files'][:2]):
                            if file_result.get('success'):
                                extracted_data = file_result.get('result', {}).get('extracted_data', {})
                                print(f"  {i+1}. {file_result['filename']}")
                                print(f"     Título: {extracted_data.get('title', 'N/A')}")
                                print(f"     Autor: {extracted_data.get('author', 'N/A')}")
                                print(f"     Tópicos DS: {extracted_data.get('data_science_topics', [])[:3]}")
                                print(f"     Linguagens: {extracted_data.get('programming_languages', [])[:3]}")
                else:
                    print(f"❌ Erro no processamento: {response.status}")
                    return False
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        return False
    
    print()
    
    # 3. Testar Workflow Orchestrator (se disponível)
    print("🔄 3. Testando Workflow Orchestrator...")
    
    orchestrator_url = "http://localhost:8080/workflow/datascience"
    workflow_request = {
        "keyword": "python programming",
        "max_downloads": 2,
        "max_pages": 1,
        "extraction_fields": [
            "title", "author", "summary", "data_science_topics",
            "programming_languages", "tools_frameworks"
        ],
        "include_analysis": True
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(orchestrator_url, json=workflow_request, timeout=600) as response:
                if response.status == 200:
                    workflow_result = await response.json()
                    print(f"✅ Workflow ID: {workflow_result['workflow_id']}")
                    print(f"📊 Status: {workflow_result['status']}")
                    print(f"⏱️ Tempo total: {workflow_result['total_execution_time']:.2f}s")
                    
                    # Mostrar resultados de análise
                    if workflow_result.get('analysis_results'):
                        analysis = workflow_result['analysis_results']
                        print(f"\n📈 Análise agregada:")
                        print(f"  Arquivos analisados: {analysis['total_files_analyzed']}")
                        print(f"  Tópicos únicos: {analysis['analysis_summary']['unique_topics']}")
                        print(f"  Linguagens únicas: {analysis['analysis_summary']['unique_languages']}")
                        print(f"  Ferramentas únicas: {analysis['analysis_summary']['unique_tools']}")
                        
                        if analysis['top_topics']:
                            print(f"  Top tópicos: {[t[0] for t in analysis['top_topics'][:3]]}")
                        if analysis['top_languages']:
                            print(f"  Top linguagens: {[l[0] for l in analysis['top_languages'][:3]]}")
                        if analysis['top_tools']:
                            print(f"  Top ferramentas: {[t[0] for t in analysis['top_tools'][:3]]}")
                else:
                    print(f"⚠️ Orchestrator não disponível (status: {response.status})")
    except Exception as e:
        print(f"⚠️ Orchestrator não disponível: {e}")
    
    print()
    
    # 4. Verificar status dos serviços
    print("🔍 4. Verificando status dos serviços...")
    
    services = [
        ("Ocean PDF Scraper", "http://localhost:8094/health"),
        ("PDF Processor", "http://localhost:8000/health"),
        ("Workflow Orchestrator", "http://localhost:8080/health")
    ]
    
    async with aiohttp.ClientSession() as session:
        for service_name, health_url in services:
            try:
                async with session.get(health_url, timeout=5) as response:
                    if response.status == 200:
                        print(f"✅ {service_name}: Saudável")
                    else:
                        print(f"⚠️ {service_name}: Status {response.status}")
            except Exception as e:
                print(f"❌ {service_name}: Não disponível ({e})")
    
    print()
    print("🎉 Teste do workflow completo finalizado!")
    print("=" * 60)
    
    return True

async def test_individual_components():
    """Testa componentes individuais"""
    
    print("🧪 Testando componentes individuais...")
    print("=" * 60)
    
    # Testar health checks
    health_urls = [
        ("Ocean PDF Scraper", "http://localhost:8094/health"),
        ("PDF Processor", "http://localhost:8000/health"),
        ("Workflow Orchestrator", "http://localhost:8080/health")
    ]
    
    async with aiohttp.ClientSession() as session:
        for service_name, health_url in health_urls:
            try:
                async with session.get(health_url, timeout=5) as response:
                    if response.status == 200:
                        health_data = await response.json()
                        print(f"✅ {service_name}: {health_data.get('status', 'unknown')}")
                    else:
                        print(f"⚠️ {service_name}: Status {response.status}")
            except Exception as e:
                print(f"❌ {service_name}: {e}")
    
    print()
    
    # Testar capabilities
    capabilities_urls = [
        ("Ocean PDF Scraper", "http://localhost:8094/capabilities"),
        ("PDF Processor", "http://localhost:8000/capabilities")
    ]
    
    async with aiohttp.ClientSession() as session:
        for service_name, caps_url in capabilities_urls:
            try:
                async with session.get(caps_url, timeout=5) as response:
                    if response.status == 200:
                        caps_data = await response.json()
                        print(f"📋 {service_name} capabilities:")
                        for key, value in caps_data.items():
                            if isinstance(value, (str, int, float)):
                                print(f"  {key}: {value}")
                    else:
                        print(f"⚠️ {service_name} capabilities: Status {response.status}")
            except Exception as e:
                print(f"❌ {service_name} capabilities: {e}")
    
    print()

if __name__ == "__main__":
    print("🚀 Teste do Sistema MCP v2.0")
    print("=" * 60)
    
    # Executar testes
    asyncio.run(test_individual_components())
    asyncio.run(test_complete_workflow())
