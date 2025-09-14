"""
MCP Server: Data Validator
Valida e estrutura dados extraídos
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any, Union
import re
import logging
from datetime import datetime
import phonenumbers
from email_validator import validate_email, EmailNotValidError
from dateutil import parser as date_parser

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ValidationRule(BaseModel):
    field: str
    rule_type: str  # "required", "format", "length", "pattern", "custom"
    value: Optional[Any] = None
    message: Optional[str] = None

class ValidationRequest(BaseModel):
    data: Dict[str, Any]
    rules: List[ValidationRule]
    strict_mode: bool = False

class ValidationResult(BaseModel):
    field: str
    valid: bool
    value: Any
    error_message: Optional[str] = None
    suggestions: Optional[List[str]] = None

class ValidationResponse(BaseModel):
    success: bool
    valid_data: Dict[str, Any]
    validation_results: List[ValidationResult]
    overall_score: float
    processing_time: float
    error_message: Optional[str] = None

app = FastAPI(
    title="Data Validator MCP",
    description="MCP Server para validação e estruturação de dados",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DataValidator:
    def __init__(self):
        self.validation_patterns = {
            "email": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            "phone": r'^[\+]?[1-9][\d]{0,15}$',
            "cnpj": r'^\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}$',
            "cpf": r'^\d{3}\.\d{3}\.\d{3}-\d{2}$',
            "cep": r'^\d{5}-?\d{3}$',
            "date": r'^\d{2}\/\d{2}\/\d{4}$',
            "url": r'^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$'
        }
    
    async def validate_data(self, request: ValidationRequest) -> ValidationResponse:
        """Valida dados conforme regras especificadas"""
        start_time = datetime.now()
        
        try:
            logger.info(f"🔄 Validando {len(request.data)} campos com {len(request.rules)} regras")
            
            validation_results = []
            valid_data = {}
            total_score = 0
            
            for rule in request.rules:
                field = rule.field
                value = request.data.get(field)
                
                result = await self._validate_field(field, value, rule)
                validation_results.append(result)
                
                if result.valid:
                    valid_data[field] = result.value
                    total_score += 1
                elif not request.strict_mode:
                    # Em modo não-strito, incluir dados mesmo com problemas
                    valid_data[field] = result.value
            
            overall_score = total_score / len(request.rules) if request.rules else 0
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ Validação concluída: {total_score}/{len(request.rules)} campos válidos")
            
            return ValidationResponse(
                success=True,
                valid_data=valid_data,
                validation_results=validation_results,
                overall_score=overall_score,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ Erro na validação: {str(e)}")
            
            return ValidationResponse(
                success=False,
                valid_data={},
                validation_results=[],
                overall_score=0,
                processing_time=processing_time,
                error_message=str(e)
            )
    
    async def _validate_field(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Valida um campo específico"""
        try:
            if rule.rule_type == "required":
                return self._validate_required(field, value, rule)
            elif rule.rule_type == "format":
                return self._validate_format(field, value, rule)
            elif rule.rule_type == "length":
                return self._validate_length(field, value, rule)
            elif rule.rule_type == "pattern":
                return self._validate_pattern(field, value, rule)
            elif rule.rule_type == "custom":
                return self._validate_custom(field, value, rule)
            else:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message=f"Tipo de regra desconhecido: {rule.rule_type}"
                )
                
        except Exception as e:
            return ValidationResult(
                field=field,
                valid=False,
                value=value,
                error_message=f"Erro na validação: {str(e)}"
            )
    
    def _validate_required(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Valida se campo é obrigatório"""
        if value is None or (isinstance(value, str) and not value.strip()):
            return ValidationResult(
                field=field,
                valid=False,
                value=value,
                error_message=rule.message or f"Campo {field} é obrigatório"
            )
        
        return ValidationResult(
            field=field,
            valid=True,
            value=value
        )
    
    def _validate_format(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Valida formato específico"""
        if not value:
            return ValidationResult(field=field, valid=True, value=value)
        
        value_str = str(value)
        format_type = rule.value or "text"
        
        if format_type == "email":
            try:
                validate_email(value_str)
                return ValidationResult(field=field, valid=True, value=value)
            except EmailNotValidError:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message="Formato de email inválido",
                    suggestions=["Verifique se o email contém @ e domínio válido"]
                )
        
        elif format_type == "phone":
            try:
                parsed_phone = phonenumbers.parse(value_str, "BR")
                if phonenumbers.is_valid_number(parsed_phone):
                    return ValidationResult(field=field, valid=True, value=value)
                else:
                    return ValidationResult(
                        field=field,
                        valid=False,
                        value=value,
                        error_message="Número de telefone inválido"
                    )
            except:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message="Formato de telefone inválido"
                )
        
        elif format_type == "date":
            try:
                parsed_date = date_parser.parse(value_str)
                return ValidationResult(field=field, valid=True, value=parsed_date.isoformat())
            except:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message="Formato de data inválido",
                    suggestions=["Use formato DD/MM/AAAA"]
                )
        
        elif format_type == "cnpj":
            if self._validate_cnpj(value_str):
                return ValidationResult(field=field, valid=True, value=value)
            else:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message="CNPJ inválido"
                )
        
        elif format_type == "cpf":
            if self._validate_cpf(value_str):
                return ValidationResult(field=field, valid=True, value=value)
            else:
                return ValidationResult(
                    field=field,
                    valid=False,
                    value=value,
                    error_message="CPF inválido"
                )
        
        return ValidationResult(field=field, valid=True, value=value)
    
    def _validate_length(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Valida comprimento do campo"""
        if not value:
            return ValidationResult(field=field, valid=True, value=value)
        
        value_str = str(value)
        min_length = rule.value.get("min", 0) if isinstance(rule.value, dict) else 0
        max_length = rule.value.get("max", 1000) if isinstance(rule.value, dict) else 1000
        
        if len(value_str) < min_length:
            return ValidationResult(
                field=field,
                valid=False,
                value=value,
                error_message=f"Campo deve ter pelo menos {min_length} caracteres"
            )
        
        if len(value_str) > max_length:
            return ValidationResult(
                field=field,
                valid=False,
                value=value,
                error_message=f"Campo deve ter no máximo {max_length} caracteres"
            )
        
        return ValidationResult(field=field, valid=True, value=value)
    
    def _validate_pattern(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Valida padrão regex"""
        if not value:
            return ValidationResult(field=field, valid=True, value=value)
        
        pattern = rule.value
        if not re.match(pattern, str(value)):
            return ValidationResult(
                field=field,
                valid=False,
                value=value,
                error_message=rule.message or f"Valor não corresponde ao padrão esperado"
            )
        
        return ValidationResult(field=field, valid=True, value=value)
    
    def _validate_custom(self, field: str, value: Any, rule: ValidationRule) -> ValidationResult:
        """Validação customizada"""
        # Implementar validações específicas do domínio
        return ValidationResult(field=field, valid=True, value=value)
    
    def _validate_cnpj(self, cnpj: str) -> bool:
        """Valida CNPJ"""
        cnpj = re.sub(r'[^0-9]', '', cnpj)
        if len(cnpj) != 14:
            return False
        
        # Algoritmo de validação CNPJ
        weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        
        sum1 = sum(int(cnpj[i]) * weights1[i] for i in range(12))
        digit1 = 11 - (sum1 % 11)
        if digit1 >= 10:
            digit1 = 0
        
        sum2 = sum(int(cnpj[i]) * weights2[i] for i in range(13))
        digit2 = 11 - (sum2 % 11)
        if digit2 >= 10:
            digit2 = 0
        
        return cnpj[12] == str(digit1) and cnpj[13] == str(digit2)
    
    def _validate_cpf(self, cpf: str) -> bool:
        """Valida CPF"""
        cpf = re.sub(r'[^0-9]', '', cpf)
        if len(cpf) != 11:
            return False
        
        # Algoritmo de validação CPF
        weights1 = [10, 9, 8, 7, 6, 5, 4, 3, 2]
        weights2 = [11, 10, 9, 8, 7, 6, 5, 4, 3, 2]
        
        sum1 = sum(int(cpf[i]) * weights1[i] for i in range(9))
        digit1 = 11 - (sum1 % 11)
        if digit1 >= 10:
            digit1 = 0
        
        sum2 = sum(int(cpf[i]) * weights2[i] for i in range(10))
        digit2 = 11 - (sum2 % 11)
        if digit2 >= 10:
            digit2 = 0
        
        return cpf[9] == str(digit1) and cpf[10] == str(digit2)

# Instanciar validador
data_validator = DataValidator()

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "mcp_server": "Data Validator",
        "version": "1.0.0",
        "status": "running",
        "capabilities": [
            "Validação de campos obrigatórios",
            "Validação de formatos (email, telefone, data)",
            "Validação de comprimento",
            "Validação com regex",
            "Validação de CNPJ/CPF",
            "Modo estrito e flexível"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/validate", response_model=ValidationResponse)
async def validate_data(request: ValidationRequest):
    """Valida dados conforme regras"""
    return await data_validator.validate_data(request)

@app.get("/capabilities")
async def get_capabilities():
    """Retorna capacidades do MCP"""
    return {
        "supported_formats": list(data_validator.validation_patterns.keys()),
        "rule_types": ["required", "format", "length", "pattern", "custom"],
        "validation_features": [
            "Email validation",
            "Phone number validation",
            "Date parsing",
            "CNPJ/CPF validation",
            "Custom regex patterns"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
