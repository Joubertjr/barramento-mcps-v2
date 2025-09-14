"""
Testes automatizados para Ocean PDF Scraper MCP Server
Implementa testes unitários, integração e performance
"""

import pytest
import asyncio
import aiohttp
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
import json

# Importar o módulo principal
import sys
sys.path.append(str(Path(__file__).parent.parent))
from main import OceanPDFScraper, app
from config.settings import OceanPDFConfig
from config.observability import observability
from config.governance import governance

class TestOceanPDFScraper:
    """Testes para a classe principal OceanPDFScraper"""
    
    @pytest.fixture
    def scraper(self):
        """Fixture para instância do scraper"""
        return OceanPDFScraper()
    
    @pytest.fixture
    def temp_download_dir(self):
        """Fixture para diretório temporário de downloads"""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    def test_scraper_initialization(self, scraper):
        """Teste de inicialização do scraper"""
        assert scraper.base_url == "https://oceanofpdf.com"
        assert scraper.search_url == "https://oceanofpdf.com/?s="
    
    @pytest.mark.asyncio
    async def test_search_books_success(self, scraper):
        """Teste de busca de livros com sucesso"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock da resposta HTTP
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value="<html>Mock HTML content</html>")
            mock_response.__aenter__.return_value = mock_response
            mock_get.return_value = mock_response
            
            # Mock do parser HTML
            with patch.object(scraper, '_parse_search_results') as mock_parse:
                mock_parse.return_value = [
                    Mock(title="Test Book 1", download_url="http://example.com/book1.pdf"),
                    Mock(title="Test Book 2", download_url="http://example.com/book2.pdf")
                ]
                
                results = await scraper.search_books("test keyword", max_results=2)
                
                assert len(results) == 2
                assert results[0].title == "Test Book 1"
                assert results[1].title == "Test Book 2"
    
    @pytest.mark.asyncio
    async def test_download_pdf_success(self, scraper, temp_download_dir):
        """Teste de download de PDF com sucesso"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock da resposta HTTP
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.read = AsyncMock(return_value=b"Mock PDF content")
            mock_response.__aenter__.return_value = mock_response
            mock_get.return_value = mock_response
            
            # Mock do content type
            mock_response.headers = {'Content-Type': 'application/pdf'}
            
            result = await scraper.download_pdf(
                "http://example.com/book.pdf", 
                temp_download_dir / "test_book.pdf"
            )
            
            assert result.success == True
            assert result.file_path == temp_download_dir / "test_book.pdf"
            assert result.file_size > 0
    
    @pytest.mark.asyncio
    async def test_download_pdf_failure(self, scraper, temp_download_dir):
        """Teste de download de PDF com falha"""
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock de erro HTTP
            mock_response = AsyncMock()
            mock_response.status = 404
            mock_response.__aenter__.return_value = mock_response
            mock_get.return_value = mock_response
            
            result = await scraper.download_pdf(
                "http://example.com/nonexistent.pdf", 
                temp_download_dir / "test_book.pdf"
            )
            
            assert result.success == False
            assert "404" in result.error
    
    def test_move_downloaded_files_success(self, scraper, temp_download_dir):
        """Teste de movimentação de arquivos com sucesso"""
        # Criar arquivos de teste
        test_files = [
            temp_download_dir / "book1.pdf",
            temp_download_dir / "book2.pdf"
        ]
        
        for file_path in test_files:
            file_path.write_text("Mock PDF content")
        
        # Mock dos diretórios
        with patch.object(Path, 'mkdir') as mock_mkdir:
            with patch('shutil.move') as mock_move:
                result = scraper.move_downloaded_files_to_verified("test")
                
                assert result["success"] == True
                assert result["total_files"] == 2
                assert len(result["moved_files"]) == 2
    
    def test_move_downloaded_files_no_files(self, scraper, temp_download_dir):
        """Teste de movimentação quando não há arquivos"""
        # Mock dos diretórios vazios
        with patch.object(Path, 'glob', return_value=[]):
            result = scraper.move_downloaded_files_to_verified("test")
            
            assert result["success"] == True
            assert result["total_files"] == 0
            assert len(result["moved_files"]) == 0

class TestAPIEndpoints:
    """Testes para endpoints da API"""
    
    @pytest.fixture
    def client(self):
        """Fixture para cliente de teste"""
        from fastapi.testclient import TestClient
        return TestClient(app)
    
    def test_root_endpoint(self, client):
        """Teste do endpoint raiz"""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["mcp_server"] == "Ocean PDF Scraper"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
    
    def test_health_endpoint(self, client):
        """Teste do endpoint de saúde"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_capabilities_endpoint(self, client):
        """Teste do endpoint de capacidades"""
        response = client.get("/capabilities")
        assert response.status_code == 200
        
        data = response.json()
        assert "max_downloads" in data
        assert "supported_formats" in data
        assert "estimated_time" in data
    
    @pytest.mark.asyncio
    async def test_workflow_endpoint_success(self, client):
        """Teste do endpoint de workflow com sucesso"""
        with patch('main.scraper') as mock_scraper:
            # Mock dos métodos do scraper
            mock_scraper.search_books = AsyncMock(return_value=[
                Mock(title="Test Book", download_url="http://example.com/book.pdf")
            ])
            mock_scraper.download_pdf = AsyncMock(return_value=Mock(
                success=True, 
                file_path=Path("/tmp/test.pdf"),
                download_time=1.0
            ))
            mock_scraper.move_downloaded_files_to_verified = Mock(return_value={
                "success": True,
                "moved_files": [{"filename": "test.pdf", "size": 1000}],
                "total_files": 1,
                "total_size_mb": 0.001
            })
            
            response = client.post(
                "/workflow/ocean_pdf",
                json={
                    "keyword": "test",
                    "max_downloads": 1,
                    "max_pages": 1
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert data["successful_downloads"] == 1

class TestObservability:
    """Testes para sistema de observabilidade"""
    
    def test_observability_initialization(self):
        """Teste de inicialização do sistema de observabilidade"""
        assert observability is not None
        assert observability.logger is not None
    
    def test_structured_logging(self, capsys):
        """Teste de logging estruturado"""
        observability.log_structured("info", "test_event", test_param="value")
        
        captured = capsys.readouterr()
        log_data = json.loads(captured.out.strip())
        
        assert log_data["level"] == "info"
        assert log_data["event"] == "test_event"
        assert log_data["test_param"] == "value"
    
    def test_metrics_tracking(self):
        """Teste de tracking de métricas"""
        # Teste não deve falhar
        observability.track_download("test", "success", 1000, 1.5)
        observability.track_verification("success", 5, 10.5)
        observability.track_workflow("test", 10, 30.0, 8)
        observability.track_error("network", "download", "Connection failed")

class TestGovernance:
    """Testes para sistema de governança"""
    
    def test_governance_initialization(self):
        """Teste de inicialização do sistema de governança"""
        assert governance is not None
        assert governance.governance_config is not None
    
    def test_snapshot_creation(self, temp_download_dir):
        """Teste de criação de snapshot"""
        mcp_config = {
            "version": "1.0.0",
            "max_downloads": 10,
            "timeout": 30
        }
        
        with patch.object(governance, '_commit_snapshot'):
            snapshot_id = governance.create_mcp_snapshot(mcp_config)
            
            assert snapshot_id is not None
            assert len(snapshot_id) == 16
    
    def test_compliance_check(self, temp_download_dir):
        """Teste de verificação de compliance"""
        # Criar arquivo de teste
        test_file = temp_download_dir / "test.pdf"
        test_file.write_text("Test content")
        
        mcp_config = {"version": "1.0.0"}
        
        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.glob', return_value=[test_file]):
                with patch.object(test_file, 'stat', return_value=Mock(st_size=1000)):
                    compliance = governance._run_compliance_check(mcp_config)
                    
                    assert compliance["passed"] == True
                    assert len(compliance["checks"]) == 2
    
    def test_deployment_validation(self):
        """Teste de validação de deployment"""
        # Teste ambiente permitido
        result = governance.validate_deployment("dev")
        assert result["allowed"] == True
        
        # Teste ambiente não configurado
        result = governance.validate_deployment("unknown")
        assert result["allowed"] == False
        assert "not configured" in result["reason"]

class TestPerformance:
    """Testes de performance"""
    
    @pytest.mark.asyncio
    async def test_concurrent_downloads(self):
        """Teste de downloads concorrentes"""
        scraper = OceanPDFScraper()
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.read = AsyncMock(return_value=b"Mock PDF content")
            mock_response.__aenter__.return_value = mock_response
            mock_get.return_value = mock_response
            
            # Teste com múltiplos downloads simultâneos
            tasks = []
            for i in range(5):
                task = scraper.download_pdf(
                    f"http://example.com/book{i}.pdf",
                    Path(f"/tmp/book{i}.pdf")
                )
                tasks.append(task)
            
            results = await asyncio.gather(*tasks)
            
            assert len(results) == 5
            assert all(result.success for result in results)
    
    def test_memory_usage(self):
        """Teste de uso de memória"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Simular operação que usa memória
        large_data = [f"test_data_{i}" for i in range(10000)]
        
        current_memory = process.memory_info().rss
        memory_increase = current_memory - initial_memory
        
        # Verificar que o aumento de memória é razoável (< 100MB)
        assert memory_increase < 100 * 1024 * 1024
        
        del large_data

# Configuração do pytest
@pytest.fixture(scope="session")
def event_loop():
    """Cria event loop para toda a sessão de testes"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

# Comandos para executar os testes:
# pytest tests/test_main.py -v
# pytest tests/test_main.py::TestOceanPDFScraper -v
# pytest tests/test_main.py::TestPerformance -v --tb=short
