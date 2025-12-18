"""
Módulo para classificação semântica de atos administrativos usando LLM
"""

import json
import logging
import os
from typing import Dict, Optional, List
import openai
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class ClassificadorAtos:
    """Classificador de atos administrativos usando LLM"""
    
    def __init__(self, provider: str = "openai", model: str = "gpt-4-turbo-preview", 
                 api_key: Optional[str] = None, temperatura: float = 0.1):
        """
        Inicializa o classificador
        
        Args:
            provider: Provedor de LLM ("openai" ou "anthropic")
            model: Nome do modelo a usar
            api_key: Chave de API (se None, usa variável de ambiente)
            temperatura: Temperatura para geração (padrão: 0.1 para mais determinístico)
        """
        self.provider = provider.lower()
        self.model = model
        self.temperatura = temperatura
        
        if provider == "openai":
            self.client = openai.OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        elif provider == "anthropic":
            self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        else:
            raise ValueError(f"Provedor não suportado: {provider}")
    
    def classificar(self, trecho: str, categorias: List[str]) -> Optional[Dict]:
        """
        Classifica um trecho de texto e extrai informações estruturadas
        
        Args:
            trecho: Trecho de texto para classificar
            categorias: Lista de categorias possíveis
            
        Returns:
            Dicionário com informações estruturadas ou None se falhar
        """
        try:
            prompt = self._construir_prompt(trecho, categorias)
            
            if self.provider == "openai":
                resposta = self._classificar_openai(prompt)
            elif self.provider == "anthropic":
                resposta = self._classificar_anthropic(prompt)
            else:
                raise ValueError(f"Provedor não suportado: {self.provider}")
            
            if resposta:
                resultado = self._parsear_resposta(resposta)
                logger.info(f"Classificação realizada: {resultado.get('tipo_ato', 'N/A')}")
                return resultado
            else:
                logger.warning("Resposta vazia do LLM")
                return None
                
        except Exception as e:
            logger.error(f"Erro ao classificar trecho: {e}", exc_info=True)
            return None
    
    def _construir_prompt(self, trecho: str, categorias: List[str]) -> str:
        """Constrói o prompt para o LLM"""
        categorias_str = "\n".join(f"- {cat}" for cat in categorias)
        
        prompt = f"""Você está analisando um texto publicado no Diário Oficial do Estado de Alagoas.

Classifique o tipo de ato administrativo e extraia informações relevantes.

CATEGORIAS DISPONÍVEIS:
{categorias_str}

TEXTO PARA ANALISAR:
{trecho}

INSTRUÇÕES:
1. Classifique o tipo de ato em UMA das categorias disponíveis
2. Extraia o número do ato (se houver)
3. Extraia a data de publicação (se mencionada no texto)
4. Extraia nome de pessoas mencionadas (se houver)
5. Extraia cargos mencionados (se houver)
6. Crie um resumo breve do ato
7. Retorne APENAS um JSON válido, sem texto adicional

FORMATO DE SAÍDA (JSON):
{{
  "fonte": "Diário Oficial do Estado de Alagoas",
  "orgao": "UNCISAL",
  "tipo_ato": "",
  "numero_ato": "",
  "data_publicacao": "",
  "nome_pessoa": "",
  "cargo": "",
  "resumo": "",
  "trecho_original": ""
}}

Use null para campos não aplicáveis ou não encontrados.
"""
        return prompt
    
    def _classificar_openai(self, prompt: str) -> Optional[str]:
        """Classifica usando OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Você é um assistente especializado em análise de documentos oficiais. Retorne APENAS JSON válido, sem texto adicional."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperatura,
                max_tokens=2000,
                response_format={"type": "json_object"} if "gpt-4" in self.model.lower() else None
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Erro na chamada OpenAI: {e}")
            return None
    
    def _classificar_anthropic(self, prompt: str) -> Optional[str]:
        """Classifica usando Anthropic"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=self.temperatura,
                system="Você é um assistente especializado em análise de documentos oficiais. Retorne APENAS JSON válido, sem texto adicional.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Erro na chamada Anthropic: {e}")
            return None
    
    def _parsear_resposta(self, resposta: str) -> Dict:
        """Parseia a resposta do LLM em dicionário"""
        try:
            # Tentar extrair JSON da resposta (pode ter texto antes/depois)
            resposta_limpa = resposta.strip()
            
            # Se resposta começa com ```json ou ```, remover
            if resposta_limpa.startswith("```json"):
                resposta_limpa = resposta_limpa[7:]
            elif resposta_limpa.startswith("```"):
                resposta_limpa = resposta_limpa[3:]
            
            # Remover ``` no final
            resposta_limpa = resposta_limpa.rstrip("`").strip()
            
            # Parsear JSON
            resultado = json.loads(resposta_limpa)
            
            # Validar campos obrigatórios
            campos_obrigatorios = ["fonte", "orgao", "tipo_ato"]
            for campo in campos_obrigatorios:
                if campo not in resultado:
                    resultado[campo] = None
            
            # Garantir que campos opcionais existam
            campos_opcionais = ["numero_ato", "data_publicacao", "nome_pessoa", 
                              "cargo", "resumo", "trecho_original"]
            for campo in campos_opcionais:
                if campo not in resultado:
                    resultado[campo] = None
            
            return resultado
            
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao parsear JSON da resposta: {e}")
            logger.debug(f"Resposta recebida: {resposta[:500]}")
            # Retornar estrutura básica em caso de erro
            return {
                "fonte": "Diário Oficial do Estado de Alagoas",
                "orgao": "UNCISAL",
                "tipo_ato": "Outros",
                "numero_ato": None,
                "data_publicacao": None,
                "nome_pessoa": None,
                "cargo": None,
                "resumo": "Erro ao processar classificação",
                "trecho_original": None
            }

