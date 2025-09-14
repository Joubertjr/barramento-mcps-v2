"""
MCP Server: Markdown Processor
Processa arquivos Markdown e converte para diferentes formatos
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Union
import markdown
import frontmatter
import yaml
import logging
from datetime import datetime
import io
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MarkdownProcessingRequest(BaseModel):
    content: str
    output_format: str = "html"  # html, json, yaml, plain
    extract_frontmatter: bool = True
    include_metadata: bool = True
    markdown_extensions: Optional[List[str]] = None

class MarkdownProcessingResponse(BaseModel):
    success: bool
    processed_content: str
    frontmatter: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    processing_time: float
    error_message: Optional[str] = None

class MarkdownValidationRequest(BaseModel):
    content: str
    check_syntax: bool = True
    check_links: bool = False

class MarkdownValidationResponse(BaseModel):
    valid: bool
    errors: List[str] = []
    warnings: List[str] = []
    statistics: Dict[str, Any] = {}

app = FastAPI(
    title="Markdown Processor MCP",
    description="MCP Server para processamento e conversão de arquivos Markdown",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MarkdownProcessor:
    def __init__(self):
        self.supported_formats = ["html", "json", "yaml", "plain"]
        self.markdown_extensions = [
            'markdown.extensions.tables',
            'markdown.extensions.fenced_code',
            'markdown.extensions.codehilite',
            'markdown.extensions.toc',
            'markdown.extensions.attr_list',
            'markdown.extensions.def_list',
            'markdown.extensions.footnotes',
            'markdown.extensions.md_in_html'
        ]
    
    async def process_markdown(self, request: MarkdownProcessingRequest) -> MarkdownProcessingResponse:
        """Processa conteúdo Markdown e converte para formato especificado"""
        start_time = datetime.now()
        
        try:
            logger.info(f"🔄 Processando Markdown para formato: {request.output_format}")
            
            # 1. Extrair frontmatter se solicitado
            frontmatter_data = None
            content = request.content
            
            if request.extract_frontmatter:
                try:
                    post = frontmatter.loads(request.content)
                    frontmatter_data = post.metadata
                    content = post.content
                except Exception as e:
                    logger.warning(f"Erro ao extrair frontmatter: {str(e)}")
            
            # 2. Processar Markdown
            processed_content = await self._convert_markdown(content, request.output_format, request.markdown_extensions)
            
            # 3. Coletar metadados
            metadata = None
            if request.include_metadata:
                metadata = await self._collect_metadata(content)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ Markdown processado com sucesso em {processing_time:.2f}s")
            
            return MarkdownProcessingResponse(
                success=True,
                processed_content=processed_content,
                frontmatter=frontmatter_data,
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ Erro ao processar Markdown: {str(e)}")
            
            return MarkdownProcessingResponse(
                success=False,
                processed_content="",
                processing_time=processing_time,
                error_message=str(e)
            )
    
    async def _convert_markdown(self, content: str, output_format: str, extensions: Optional[List[str]] = None) -> str:
        """Converte Markdown para formato especificado"""
        if output_format == "html":
            return self._markdown_to_html(content, extensions)
        elif output_format == "json":
            return self._markdown_to_json(content)
        elif output_format == "yaml":
            return self._markdown_to_yaml(content)
        elif output_format == "plain":
            return self._markdown_to_plain(content)
        else:
            raise ValueError(f"Formato não suportado: {output_format}")
    
    def _markdown_to_html(self, content: str, extensions: Optional[List[str]] = None) -> str:
        """Converte Markdown para HTML"""
        if extensions is None:
            extensions = self.markdown_extensions
        
        md = markdown.Markdown(extensions=extensions)
        return md.convert(content)
    
    def _markdown_to_json(self, content: str) -> str:
        """Converte Markdown para JSON estruturado"""
        import json
        
        # Extrair seções
        sections = self._extract_sections(content)
        
        # Extrair links
        links = self._extract_links(content)
        
        # Extrair imagens
        images = self._extract_images(content)
        
        # Extrair código
        code_blocks = self._extract_code_blocks(content)
        
        result = {
            "content": content,
            "sections": sections,
            "links": links,
            "images": images,
            "code_blocks": code_blocks,
            "word_count": len(content.split()),
            "character_count": len(content)
        }
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    def _markdown_to_yaml(self, content: str) -> str:
        """Converte Markdown para YAML"""
        sections = self._extract_sections(content)
        
        result = {
            "content": content,
            "sections": sections,
            "metadata": {
                "word_count": len(content.split()),
                "character_count": len(content),
                "sections_count": len(sections)
            }
        }
        
        return yaml.dump(result, default_flow_style=False, allow_unicode=True)
    
    def _markdown_to_plain(self, content: str) -> str:
        """Converte Markdown para texto plano"""
        # Remover sintaxe Markdown
        plain_text = content
        
        # Remover headers
        plain_text = re.sub(r'^#{1,6}\s+', '', plain_text, flags=re.MULTILINE)
        
        # Remover bold/italic
        plain_text = re.sub(r'\*\*(.*?)\*\*', r'\1', plain_text)
        plain_text = re.sub(r'\*(.*?)\*', r'\1', plain_text)
        plain_text = re.sub(r'__(.*?)__', r'\1', plain_text)
        plain_text = re.sub(r'_(.*?)_', r'\1', plain_text)
        
        # Remover links (manter texto)
        plain_text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', plain_text)
        
        # Remover imagens
        plain_text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', r'\1', plain_text)
        
        # Remover código inline
        plain_text = re.sub(r'`([^`]+)`', r'\1', plain_text)
        
        # Remover blocos de código
        plain_text = re.sub(r'```[\s\S]*?```', '', plain_text)
        
        # Remover listas
        plain_text = re.sub(r'^[\s]*[-*+]\s+', '', plain_text, flags=re.MULTILINE)
        plain_text = re.sub(r'^[\s]*\d+\.\s+', '', plain_text, flags=re.MULTILINE)
        
        # Limpar espaços extras
        plain_text = re.sub(r'\n\s*\n', '\n\n', plain_text)
        plain_text = plain_text.strip()
        
        return plain_text
    
    def _extract_sections(self, content: str) -> List[Dict[str, Any]]:
        """Extrai seções do Markdown"""
        sections = []
        lines = content.split('\n')
        current_section = None
        
        for i, line in enumerate(lines):
            if line.startswith('#'):
                if current_section:
                    sections.append(current_section)
                
                level = len(line) - len(line.lstrip('#'))
                title = line.lstrip('# ').strip()
                
                current_section = {
                    "level": level,
                    "title": title,
                    "line_number": i + 1,
                    "content": []
                }
            elif current_section:
                current_section["content"].append(line)
        
        if current_section:
            sections.append(current_section)
        
        return sections
    
    def _extract_links(self, content: str) -> List[Dict[str, str]]:
        """Extrai links do Markdown"""
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        links = []
        
        for match in re.finditer(link_pattern, content):
            links.append({
                "text": match.group(1),
                "url": match.group(2),
                "position": match.start()
            })
        
        return links
    
    def _extract_images(self, content: str) -> List[Dict[str, str]]:
        """Extrai imagens do Markdown"""
        image_pattern = r'!\[([^\]]*)\]\(([^\)]+)\)'
        images = []
        
        for match in re.finditer(image_pattern, content):
            images.append({
                "alt": match.group(1),
                "src": match.group(2),
                "position": match.start()
            })
        
        return images
    
    def _extract_code_blocks(self, content: str) -> List[Dict[str, Any]]:
        """Extrai blocos de código do Markdown"""
        code_pattern = r'```(\w+)?\n(.*?)```'
        code_blocks = []
        
        for match in re.finditer(code_pattern, content, re.DOTALL):
            code_blocks.append({
                "language": match.group(1) or "text",
                "code": match.group(2).strip(),
                "position": match.start()
            })
        
        return code_blocks
    
    async def _collect_metadata(self, content: str) -> Dict[str, Any]:
        """Coleta metadados do conteúdo Markdown"""
        return {
            "word_count": len(content.split()),
            "character_count": len(content),
            "line_count": len(content.split('\n')),
            "sections_count": len(re.findall(r'^#+\s+', content, re.MULTILINE)),
            "links_count": len(re.findall(r'\[([^\]]+)\]\([^\)]+\)', content)),
            "images_count": len(re.findall(r'!\[([^\]]*)\]\([^\)]+\)', content)),
            "code_blocks_count": len(re.findall(r'```[\s\S]*?```', content)),
            "tables_count": len(re.findall(r'\|.*\|', content))
        }
    
    async def validate_markdown(self, request: MarkdownValidationRequest) -> MarkdownValidationResponse:
        """Valida sintaxe e estrutura do Markdown"""
        errors = []
        warnings = []
        
        try:
            if request.check_syntax:
                # Verificar sintaxe básica
                syntax_errors = self._check_syntax(request.content)
                errors.extend(syntax_errors)
            
            if request.check_links:
                # Verificar links (implementação básica)
                link_warnings = self._check_links(request.content)
                warnings.extend(link_warnings)
            
            # Coletar estatísticas
            statistics = await self._collect_metadata(request.content)
            
            return MarkdownValidationResponse(
                valid=len(errors) == 0,
                errors=errors,
                warnings=warnings,
                statistics=statistics
            )
            
        except Exception as e:
            return MarkdownValidationResponse(
                valid=False,
                errors=[f"Erro na validação: {str(e)}"],
                statistics={}
            )
    
    def _check_syntax(self, content: str) -> List[str]:
        """Verifica sintaxe básica do Markdown"""
        errors = []
        
        # Verificar headers malformados
        header_pattern = r'^#{1,6}\s*$'
        for i, line in enumerate(content.split('\n')):
            if re.match(header_pattern, line):
                errors.append(f"Linha {i+1}: Header vazio")
        
        # Verificar listas malformadas
        list_pattern = r'^[\s]*[-*+]\s*$'
        for i, line in enumerate(content.split('\n')):
            if re.match(list_pattern, line):
                errors.append(f"Linha {i+1}: Item de lista vazio")
        
        return errors
    
    def _check_links(self, content: str) -> List[str]:
        """Verifica links (implementação básica)"""
        warnings = []
        
        # Verificar links vazios
        empty_link_pattern = r'\[\]\([^\)]+\)'
        for match in re.finditer(empty_link_pattern, content):
            warnings.append(f"Link vazio encontrado na posição {match.start()}")
        
        return warnings

# Instanciar processador
markdown_processor = MarkdownProcessor()

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "Markdown Processor",
        "version": "1.0.0",
        "status": "running",
        "capabilities": [
            "Conversão Markdown para HTML",
            "Conversão Markdown para JSON",
            "Conversão Markdown para YAML",
            "Conversão Markdown para texto plano",
            "Extração de frontmatter",
            "Validação de sintaxe",
            "Análise de metadados"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/process", response_model=MarkdownProcessingResponse)
async def process_markdown(request: MarkdownProcessingRequest):
    """Processa conteúdo Markdown"""
    return await markdown_processor.process_markdown(request)

@app.post("/validate", response_model=MarkdownValidationResponse)
async def validate_markdown(request: MarkdownValidationRequest):
    """Valida conteúdo Markdown"""
    return await markdown_processor.validate_markdown(request)

@app.post("/upload")
async def upload_and_process(file: UploadFile = File(...)):
    """Upload e processamento de arquivo Markdown"""
    if not file.filename.endswith('.md'):
        raise HTTPException(status_code=400, detail="Arquivo deve ser .md")
    
    content = await file.read()
    content_str = content.decode('utf-8')
    
    request = MarkdownProcessingRequest(
        content=content_str,
        output_format="html",
        extract_frontmatter=True,
        include_metadata=True
    )
    
    return await markdown_processor.process_markdown(request)

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "supported_formats": markdown_processor.supported_formats,
        "markdown_extensions": markdown_processor.markdown_extensions,
        "features": [
            "Frontmatter extraction",
            "Syntax validation",
            "Link checking",
            "Metadata analysis",
            "File upload support"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
