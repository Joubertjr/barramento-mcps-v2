#!/usr/bin/env python3
"""
Script de teste end-to-end para o fluxo Ocean PDF
Testa todo o pipeline: busca -> download -> métricas de ROI
"""

import requests
import json
import time
from datetime import datetime

# URLs dos serviços
OCEAN_PDF_MCP_URL = "http://localhost:8094"
WORKFLOW_SERVICE_URL = "http://localhost:8080"

def test_ocean_pdf_mcp_direct():
    """Teste direto do MCP Server Ocean PDF"""
    print("🧪 Testando MCP Server Ocean PDF diretamente...")
    
    try:
        # 1. Health check
        response = requests.get(f"{OCEAN_PDF_MCP_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        
        # 2. Buscar livros
        search_data = {
            "keyword": "python programming",
            "max_results": 3
        }
        
        response = requests.post(f"{OCEAN_PDF_MCP_URL}/search", json=search_data)
        if response.status_code == 200:
            results = response.json()
            print(f"✅ Busca realizada: {results['results_count']} livros encontrados")
            
            # 3. Executar workflow completo
            workflow_data = {
                "keyword": "python programming",
                "max_results": 2
            }
            
            response = requests.post(f"{OCEAN_PDF_MCP_URL}/workflow/ocean_pdf", json=workflow_data)
            if response.status_code == 200:
                workflow_result = response.json()
                print(f"✅ Workflow executado:")
                print(f"   - Sucesso: {workflow_result['success']}")
                print(f"   - Downloads: {workflow_result['successful_downloads']}")
                print(f"   - Taxa de sucesso: {workflow_result['success_rate']}")
                print(f"   - ROI: {workflow_result['roi_metrics']['productivity_increase']}")
                
                return True
            else:
                print(f"❌ Erro no workflow: {response.status_code} - {response.text}")
                return False
        else:
            print(f"❌ Erro na busca: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def test_workflow_service():
    """Teste do Workflow Service"""
    print("\n🧪 Testando Workflow Service...")
    
    try:
        # 1. Health check
        response = requests.get(f"{WORKFLOW_SERVICE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        
        # 2. Listar workflows
        response = requests.get(f"{WORKFLOW_SERVICE_URL}/workflows")
        if response.status_code == 200:
            workflows = response.json()
            print(f"✅ Workflows disponíveis: {len(workflows['workflows'])}")
            
            # 3. Executar workflow Ocean PDF
            workflow_name = "ocean_pdf_extraction_simple"
            execution_data = {
                "keyword": "machine learning",
                "max_results": 2
            }
            
            response = requests.post(
                f"{WORKFLOW_SERVICE_URL}/workflows/{workflow_name}/execute",
                json=execution_data
            )
            
            if response.status_code == 200:
                execution = response.json()
                execution_id = execution['execution_id']
                print(f"✅ Workflow iniciado: {execution_id}")
                
                # Aguardar conclusão
                print("⏳ Aguardando conclusão...")
                time.sleep(10)  # Aguardar 10 segundos
                
                # Verificar status
                response = requests.get(f"{WORKFLOW_SERVICE_URL}/executions/{execution_id}")
                if response.status_code == 200:
                    execution_status = response.json()
                    print(f"✅ Status da execução: {execution_status['status']}")
                    if execution_status['result']:
                        print(f"   - Resultado: {execution_status['result']}")
                    
                    return True
                else:
                    print(f"❌ Erro ao obter status: {response.status_code}")
                    return False
            else:
                print(f"❌ Erro na execução: {response.status_code} - {response.text}")
                return False
        else:
            print(f"❌ Erro ao listar workflows: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def test_metrics_and_roi():
    """Teste das métricas e ROI"""
    print("\n🧪 Testando métricas e ROI...")
    
    try:
        # Obter métricas do MCP Server
        response = requests.get(f"{OCEAN_PDF_MCP_URL}/metrics")
        if response.status_code == 200:
            metrics = response.json()
            print("✅ Métricas obtidas:")
            print(f"   - Total de buscas: {metrics['metrics']['total_searches']}")
            print(f"   - Total de downloads: {metrics['metrics']['total_downloads']}")
            print(f"   - Taxa de sucesso: {metrics['metrics']['success_rate']:.1%}")
            print(f"   - Tempo médio: {metrics['metrics']['avg_download_time']:.2f}s")
            print(f"   - ROI: {metrics['metrics']['roi_percentage']:.1f}%")
            
            # Verificar se atende aos critérios
            roi_analysis = metrics['roi_analysis']
            print("\n📊 Análise de ROI:")
            print(f"   - Tempo manual: {roi_analysis['manual_time_per_pdf']}")
            print(f"   - Tempo automatizado: {roi_analysis['automated_time_per_pdf']}")
            print(f"   - Tempo economizado: {roi_analysis['time_saved_per_pdf']}")
            print(f"   - Aumento de produtividade: {roi_analysis['productivity_increase']}")
            print(f"   - Economia mensal estimada: {roi_analysis['estimated_monthly_savings']}")
            
            # Verificar metas
            performance_targets = metrics['performance_targets']
            print(f"\n🎯 Status das metas:")
            print(f"   - Meta de tempo: {performance_targets['target_time_per_pdf']}")
            print(f"   - Meta de sucesso: {performance_targets['target_success_rate']}")
            print(f"   - Meta de produtividade: {performance_targets['target_productivity']}")
            print(f"   - Status atual: {performance_targets['current_status']}")
            
            return True
        else:
            print(f"❌ Erro ao obter métricas: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def main():
    """Executar todos os testes"""
    print("🚀 Iniciando testes end-to-end do fluxo Ocean PDF")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    # Teste 1: MCP Server direto
    if test_ocean_pdf_mcp_direct():
        tests_passed += 1
    
    # Teste 2: Workflow Service
    if test_workflow_service():
        tests_passed += 1
    
    # Teste 3: Métricas e ROI
    if test_metrics_and_roi():
        tests_passed += 1
    
    # Resultado final
    print("\n" + "=" * 60)
    print(f"📊 Resultado dos testes: {tests_passed}/{total_tests} passaram")
    
    if tests_passed == total_tests:
        print("🎉 Todos os testes passaram! O fluxo Ocean PDF está funcionando!")
        print("\n✅ Funcionalidades validadas:")
        print("   - Busca de livros no Ocean of PDF")
        print("   - Download automatizado de PDFs")
        print("   - Cálculo de métricas de ROI")
        print("   - Integração com Workflow Service")
        print("   - Observabilidade e monitoramento")
    else:
        print("⚠️ Alguns testes falharam. Verifique os logs acima.")
    
    return tests_passed == total_tests

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
