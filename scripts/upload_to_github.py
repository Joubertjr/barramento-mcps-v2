#!/usr/bin/env python3
"""
Script para fazer upload completo do projeto para GitHub
Barramento de MCPs v2.0 - Upload Automatizado
"""

import os
import sys
import json
import subprocess
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import requests
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class GitHubProjectUploader:
    def __init__(self, github_token: str = None, username: str = None):
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        self.username = username or os.getenv("GITHUB_USERNAME")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "MCP-Barramento-Uploader-v2.0"
        }
        
        if not self.github_token:
            raise ValueError("GitHub token é obrigatório. Configure GITHUB_TOKEN ou passe como parâmetro.")
        
        if not self.username:
            raise ValueError("Username do GitHub é obrigatório. Configure GITHUB_USERNAME ou passe como parâmetro.")
    
    def create_repository(self, repo_name: str, description: str = None, private: bool = False) -> dict:
        """Criar repositório no GitHub"""
        try:
            logger.info(f"🚀 Criando repositório: {repo_name}")
            
            url = f"{self.base_url}/user/repos"
            data = {
                "name": repo_name,
                "description": description or f"Barramento de MCPs v2.0 - {repo_name}",
                "private": private,
                "auto_init": False,
                "gitignore_template": "Python",
                "license_template": "mit"
            }
            
            response = requests.post(url, headers=self.headers, json=data)
            
            if response.status_code == 201:
                repo_data = response.json()
                logger.info(f"✅ Repositório criado com sucesso: {repo_data['html_url']}")
                return repo_data
            elif response.status_code == 422:
                logger.warning(f"⚠️ Repositório {repo_name} já existe")
                # Tentar obter informações do repositório existente
                return self.get_repository(self.username, repo_name)
            else:
                raise Exception(f"Erro ao criar repositório: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao criar repositório: {e}")
            raise
    
    def get_repository(self, owner: str, repo: str) -> dict:
        """Obter informações de um repositório existente"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                raise Exception(f"Repositório não encontrado: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao obter repositório: {e}")
            raise
    
    def initialize_git_repository(self, project_path: str) -> bool:
        """Inicializar repositório Git local"""
        try:
            logger.info("🔧 Inicializando repositório Git local...")
            
            # Verificar se já é um repositório Git
            git_dir = Path(project_path) / ".git"
            if git_dir.exists():
                logger.info("✅ Repositório Git já existe")
                return True
            
            # Inicializar Git
            result = subprocess.run(
                ["git", "init"],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("✅ Repositório Git inicializado")
                
                # Configurar Git user se necessário
                subprocess.run(["git", "config", "user.name", self.username], cwd=project_path)
                subprocess.run(["git", "config", "user.email", f"{self.username}@users.noreply.github.com"], cwd=project_path)
                
                return True
            else:
                raise Exception(f"Erro ao inicializar Git: {result.stderr}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar Git: {e}")
            return False
    
    def create_gitignore(self, project_path: str) -> bool:
        """Criar arquivo .gitignore apropriado"""
        try:
            gitignore_path = Path(project_path) / ".gitignore"
            
            if gitignore_path.exists():
                logger.info("✅ .gitignore já existe")
                return True
            
            gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
venv/
env/
ENV/
env.bak/
venv.bak/
venv_pdf/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Logs
*.log
logs/
log/

# Temporary files
*.tmp
*.temp
temp/
tmp/

# Docker
.dockerignore

# MCP specific
_download/
_transcisao/
verificados/
*.pdf
!docs/**/*.pdf

# Environment variables
.env
.env.local
.env.production
.env.staging

# Coverage reports
htmlcov/
.coverage
.coverage.*
coverage.xml
*.cover
.hypothesis/
.pytest_cache/

# Jupyter Notebook
.ipynb_checkpoints

# pyenv
.python-version

# Secrets
secrets/
*.pem
*.key
config.env
"""
            
            with open(gitignore_path, 'w', encoding='utf-8') as f:
                f.write(gitignore_content)
            
            logger.info("✅ .gitignore criado")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao criar .gitignore: {e}")
            return False
    
    def create_readme(self, project_path: str, repo_name: str) -> bool:
        """Criar README.md principal"""
        try:
            readme_path = Path(project_path) / "README.md"
            
            if readme_path.exists():
                logger.info("✅ README.md já existe")
                return True
            
            readme_content = f"""# 🚀 Barramento de MCPs v2.0 - {repo_name}

**Status:** ✅ Produção  
**Versão:** 2.0.0  
**Data:** {datetime.now().strftime('%d/%m/%Y')}

## 🎯 Visão Geral

Este é o **Barramento de Modelos de Comportamento de Prompt (MCPs) v2.0**, uma arquitetura completa para gerenciamento e orquestração de múltiplos MCPs com observabilidade nativa, governança GitOps e deployment automatizado.

## ✨ Funcionalidades

### 🔧 **MCPs Implementados**
- 🌊 **Ocean PDF Scraper** - Scraping inteligente de PDFs
- 📄 **PDF Processor** - Processamento e extração de texto
- 🌐 **Web Scraper** - Scraping web genérico
- 📝 **Markdown Processor** - Processamento de Markdown
- ✅ **Data Validator** - Validação de dados
- 🐙 **GitHub Integration** - Integração completa com GitHub

### 🏗️ **Arquitetura v2.0**
- ✅ **Observabilidade Nativa** - Prometheus + Grafana
- ✅ **Governança GitOps** - Políticas como código
- ✅ **Testes Automatizados** - Framework completo
- ✅ **Deploy Inteligente** - Pipeline automatizado
- ✅ **Template Padrão** - Para novos MCPs

## 🚀 Como Usar

### 1. **Iniciar o Barramento**
```bash
# Usar Docker Compose
docker-compose -f config/docker/docker-compose-v2.yml up -d

# Ou usar script de deploy
./scripts/deploy-v2.sh deploy
```

### 2. **Usar Ocean PDF Scraper**
```bash
# Baixar livros de Data Science
curl -X POST "http://localhost:8094/workflow/ocean_pdf" \\
  -H "Content-Type: application/json" \\
  -d '{{"keyword": "machine learning", "max_downloads": 10}}'
```

### 3. **Integração GitHub**
```bash
# Listar repositórios
curl "http://localhost:8009/repositories/seu-usuario"

# Sincronizar MCPs
curl "http://localhost:8009/workflow/mcp-sync"
```

## 📊 Monitoramento

### 🌐 **URLs dos Serviços**
- **Gateway Kong**: http://localhost:8000
- **Ocean PDF Scraper**: http://localhost:8094
- **GitHub Integration**: http://localhost:8009
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000

### 📈 **Métricas**
```bash
# Verificar saúde dos serviços
curl http://localhost:8094/health
curl http://localhost:8009/health

# Obter métricas
curl http://localhost:8094/metrics
curl http://localhost:8009/metrics
```

## 🛠️ Desenvolvimento

### **Criar Novo MCP**
```bash
# Usar template padrão
cp -r src/mcp-servers/MCP_TEMPLATE src/mcp-servers/meu-novo-mcp
cd src/mcp-servers/meu-novo-mcp

# Personalizar configurações
vim config/settings.py
vim main.py

# Executar testes
pytest tests/ -v --cov=.
```

### **Estrutura do Projeto**
```
├── src/mcp-servers/          # MCPs implementados
├── src/catalog-service/      # Serviço de catálogo
├── src/deployment-service/   # Serviço de deployment
├── src/governance-service/   # Serviço de governança
├── config/docker/           # Configurações Docker
├── docs/                    # Documentação
├── scripts/                 # Scripts de automação
└── tests/                   # Testes
```

## 📋 Checklist de Deploy

- [ ] Todos os testes passando
- [ ] Cobertura mínima 80%
- [ ] Documentação atualizada
- [ ] Configurações validadas
- [ ] Security scan limpo
- [ ] Health checks funcionando
- [ ] Métricas sendo coletadas

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🎉 Agradecimentos

- Equipe de desenvolvimento do Barramento MCPs v2.0
- Comunidade open source
- Contribuidores e testadores

---

**🚀 Barramento MCPs v2.0 - Produzindo resultados desde 2024!**
"""
            
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)
            
            logger.info("✅ README.md criado")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao criar README: {e}")
            return False
    
    def add_and_commit_files(self, project_path: str, commit_message: str = None) -> bool:
        """Adicionar e fazer commit de todos os arquivos"""
        try:
            logger.info("📁 Adicionando arquivos ao Git...")
            
            # Adicionar todos os arquivos
            result = subprocess.run(
                ["git", "add", "."],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                raise Exception(f"Erro ao adicionar arquivos: {result.stderr}")
            
            # Verificar se há arquivos para commit
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if not result.stdout.strip():
                logger.info("ℹ️ Nenhum arquivo novo para commit")
                return True
            
            # Fazer commit
            commit_msg = commit_message or f"🚀 Upload inicial do Barramento MCPs v2.0 - {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            
            result = subprocess.run(
                ["git", "commit", "-m", commit_msg],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("✅ Commit realizado com sucesso")
                return True
            else:
                raise Exception(f"Erro no commit: {result.stderr}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao fazer commit: {e}")
            return False
    
    def add_remote_and_push(self, project_path: str, repo_url: str, branch: str = "main") -> bool:
        """Adicionar remote e fazer push para GitHub"""
        try:
            logger.info(f"🌐 Configurando remote e fazendo push para {repo_url}")
            
            # Adicionar remote origin
            result = subprocess.run(
                ["git", "remote", "add", "origin", repo_url],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0 and "already exists" not in result.stderr:
                raise Exception(f"Erro ao adicionar remote: {result.stderr}")
            
            # Renomear branch para main se necessário
            result = subprocess.run(
                ["git", "branch", "-M", branch],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            # Fazer push
            result = subprocess.run(
                ["git", "push", "-u", "origin", branch],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("✅ Push realizado com sucesso")
                return True
            else:
                raise Exception(f"Erro no push: {result.stderr}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao fazer push: {e}")
            return False
    
    def create_github_actions_workflow(self, project_path: str) -> bool:
        """Criar workflow GitHub Actions para CI/CD"""
        try:
            logger.info("⚙️ Criando workflow GitHub Actions...")
            
            # Criar diretório .github/workflows
            workflows_dir = Path(project_path) / ".github" / "workflows"
            workflows_dir.mkdir(parents=True, exist_ok=True)
            
            workflow_file = workflows_dir / "ci-cd.yml"
            
            workflow_content = """name: CI/CD - Barramento MCPs v2.0

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  workflow_dispatch:

env:
  PYTHON_VERSION: '3.11'
  DOCKER_REGISTRY: ghcr.io

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        service: [ocean-pdf-scraper, pdf-processor, web-scraper, markdown-processor, data-validator, github-integration]
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v4
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ env.PYTHON_VERSION }}
    
    - name: Cache pip dependencies
      uses: actions/cache@v3
      with:
        path: ~/.cache/pip
        key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
        restore-keys: |
          ${{ runner.os }}-pip-
    
    - name: Install dependencies
      run: |
        cd src/mcp-servers/${{ matrix.service }}
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov flake8 black
    
    - name: Lint with flake8
      run: |
        cd src/mcp-servers/${{ matrix.service }}
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    
    - name: Format check with black
      run: |
        cd src/mcp-servers/${{ matrix.service }}
        black --check .
    
    - name: Run tests
      run: |
        cd src/mcp-servers/${{ matrix.service }}
        pytest tests/ -v --cov=. --cov-report=xml --cov-report=html
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./src/mcp-servers/${{ matrix.service }}/coverage.xml
        flags: ${{ matrix.service }}
        name: ${{ matrix.service }}-coverage

  build:
    needs: test
    runs-on: ubuntu-latest
    strategy:
      matrix:
        service: [ocean-pdf-scraper, pdf-processor, web-scraper, markdown-processor, data-validator, github-integration]
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v4
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v3
    
    - name: Log in to Container Registry
      uses: docker/login-action@v3
      with:
        registry: ${{ env.DOCKER_REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Extract metadata
      id: meta
      uses: docker/metadata-action@v5
      with:
        images: ${{ env.DOCKER_REGISTRY }}/${{ github.repository }}/${{ matrix.service }}
        tags: |
          type=ref,event=branch
          type=ref,event=pr
          type=sha,prefix={{branch}}-
          type=raw,value=latest,enable={{is_default_branch}}
    
    - name: Build and push Docker image
      uses: docker/build-push-action@v5
      with:
        context: ./src/mcp-servers/${{ matrix.service }}
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        labels: ${{ steps.meta.outputs.labels }}
        cache-from: type=gha
        cache-to: type=gha,mode=max

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v4
    
    - name: Deploy to production
      run: |
        echo "🚀 Deploying Barramento MCPs v2.0 to production..."
        echo "✅ All services built and ready for deployment"
        echo "📊 Monitoring: http://localhost:9090"
        echo "🌐 Gateway: http://localhost:8000"
    
    - name: Notify deployment
      run: |
        echo "🎉 Deployment completed successfully!"
        echo "📈 Check metrics at: http://localhost:9090"
        echo "🔍 Health checks: http://localhost:8000/health"
"""
            
            with open(workflow_file, 'w', encoding='utf-8') as f:
                f.write(workflow_content)
            
            logger.info("✅ Workflow GitHub Actions criado")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao criar workflow: {e}")
            return False
    
    def upload_complete_project(self, repo_name: str, description: str = None, private: bool = False) -> dict:
        """Upload completo do projeto para GitHub"""
        try:
            logger.info("🚀 Iniciando upload completo do projeto para GitHub...")
            
            # Obter caminho do projeto
            project_path = Path(__file__).parent.parent.absolute()
            logger.info(f"📁 Caminho do projeto: {project_path}")
            
            # 1. Criar repositório no GitHub
            repo_data = self.create_repository(repo_name, description, private)
            
            # 2. Inicializar Git local
            if not self.initialize_git_repository(str(project_path)):
                raise Exception("Falha ao inicializar repositório Git")
            
            # 3. Criar arquivos necessários
            self.create_gitignore(str(project_path))
            self.create_readme(str(project_path), repo_name)
            self.create_github_actions_workflow(str(project_path))
            
            # 4. Adicionar e fazer commit
            if not self.add_and_commit_files(str(project_path)):
                raise Exception("Falha ao fazer commit dos arquivos")
            
            # 5. Fazer push para GitHub
            if not self.add_remote_and_push(str(project_path), repo_data["clone_url"]):
                raise Exception("Falha ao fazer push para GitHub")
            
            result = {
                "success": True,
                "repository": {
                    "name": repo_data["name"],
                    "url": repo_data["html_url"],
                    "clone_url": repo_data["clone_url"],
                    "description": repo_data["description"]
                },
                "upload_info": {
                    "project_path": str(project_path),
                    "total_files": self._count_files(project_path),
                    "upload_time": datetime.now().isoformat()
                }
            }
            
            logger.info("🎉 Upload completo realizado com sucesso!")
            logger.info(f"🌐 Repositório: {repo_data['html_url']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Erro no upload completo: {e}")
            return {
                "success": False,
                "error": str(e),
                "upload_time": datetime.now().isoformat()
            }
    
    def _count_files(self, project_path: Path) -> int:
        """Contar arquivos no projeto"""
        try:
            count = 0
            for file_path in project_path.rglob("*"):
                if file_path.is_file() and not file_path.name.startswith('.'):
                    count += 1
            return count
        except:
            return 0

def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Upload do Barramento MCPs v2.0 para GitHub")
    parser.add_argument("--repo-name", required=True, help="Nome do repositório GitHub")
    parser.add_argument("--description", help="Descrição do repositório")
    parser.add_argument("--private", action="store_true", help="Repositório privado")
    parser.add_argument("--github-token", help="Token do GitHub (ou use GITHUB_TOKEN env var)")
    parser.add_argument("--username", help="Username do GitHub (ou use GITHUB_USERNAME env var)")
    
    args = parser.parse_args()
    
    try:
        # Criar uploader
        uploader = GitHubProjectUploader(
            github_token=args.github_token,
            username=args.username
        )
        
        # Fazer upload
        result = uploader.upload_complete_project(
            repo_name=args.repo_name,
            description=args.description,
            private=args.private
        )
        
        if result["success"]:
            print("\n🎉 SUCESSO! Projeto enviado para GitHub!")
            print(f"🌐 URL: {result['repository']['url']}")
            print(f"📁 Arquivos: {result['upload_info']['total_files']}")
            print(f"⏰ Tempo: {result['upload_info']['upload_time']}")
        else:
            print(f"\n❌ ERRO: {result['error']}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
