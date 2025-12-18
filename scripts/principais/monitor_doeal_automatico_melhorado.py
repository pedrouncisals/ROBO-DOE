# -*- coding: utf-8 -*-
"""
Script automatizado para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas (DOE/AL).
VERSÃO MELHORADA com funcionalidades do ROBO 2:
- Descoberta automática de IDs via API
- Validação de PDFs com hash SHA-256
- Normalização de texto
- Filtro inteligente de palavras-chave
- Tratamento robusto de erros
"""

import os
import sys
import re
import logging
import requests
import pdfplumber
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import time
import urllib3

# Adicionar caminho para módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Importar novos módulos
from coleta.api_doeal import ColetorDOEAL
from processamento.normalizacao import NormalizadorTexto
from processamento.filtro import FiltroPalavrasChave
from utils.validacao import validar_pdf, calcular_hash_sha256, verificar_duplicata
from extracao.pdf_parser import PDFParser

# Importar módulos opcionais (Fase 2)
try:
    from classificacao.classificador import ClassificadorAtos
    CLASSIFICACAO_DISPONIVEL = True
except ImportError:
    CLASSIFICACAO_DISPONIVEL = False
    # logger será definido depois

# Desabilita avisos de SSL para URLs problemáticas
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===================== CONFIGURAÇÕES =====================
# Telegram
TELEGRAM_TOKEN = 'SEU_TOKEN_AQUI'  # Coloque seu token do bot
TELEGRAM_CHAT_ID = 'SEU_CHAT_ID_AQUI'  # Coloque seu chat_id

# Configurações de pasta
PDF_DIR = Path('pdfs_doeal')
LOG_DIR = Path('logs')
DATA_DIR = Path('data')

# Configuração de retry
MAX_RETRIES = 3
RETRY_DELAY = 5  # segundos

# Palavras-chave para busca
PALAVRAS_CHAVE = [
    'UNCISAL',
    'Uncisal',
    'Universidade Estadual de Ciências da Saúde',
    'Universidade Estadual de Ciências da Saúde de Alagoas',
    'Nomear',
    'nomeação',
    'nomeacao',
    'PORTARIA',
]

# Unidades da UNCISAL
UNIDADES_UNCISAL = [
    'Hospital Portugal Ramalho',
    'Hospital Escola Dr. Helvio Auto',
    'Unidade de Emergência',
    'Escola Técnica de Saúde',
    'UNCISAL',
    'Maternidade Escola Santa Mônica',
    'Hospital Universitário',
    'Hospital Escola',
]

# =========================================================

# Cria diretórios necessários
PDF_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Configuração do logging
log_filename = f"monitor_doeal_{datetime.now().strftime('%Y%m%d')}.log"
logging.basicConfig(
    filename=LOG_DIR / log_filename,
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)

# Avisar sobre classificação se não disponível
if not CLASSIFICACAO_DISPONIVEL:
    logger.warning("Classificação com LLM não disponível. Instale: pip install openai ou anthropic")

# Inicializar componentes melhorados
coletor = ColetorDOEAL(diretorio_pdfs=str(PDF_DIR))
normalizador = NormalizadorTexto()
filtro = FiltroPalavrasChave(PALAVRAS_CHAVE)
parser_pdf = PDFParser(forcar_ocr=False)  # OCR como fallback automático

# Inicializar classificador LLM (opcional - Fase 2)
classificador_llm = None
if CLASSIFICACAO_DISPONIVEL:
    try:
        import os
        provider = os.getenv("LLM_PROVIDER", "openai")
        model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        classificador_llm = ClassificadorAtos(provider=provider, model=model)
        logger.info(f"Classificador LLM inicializado: {provider}/{model}")
    except Exception as e:
        logger.warning(f"Não foi possível inicializar classificador LLM: {e}")
        classificador_llm = None

# Categorias para classificação
CATEGORIAS_ATOS = [
    "Nomeação",
    "Exoneração",
    "Designação",
    "Lei",
    "Decreto",
    "Portaria",
    "Edital",
    "Reajuste / Subsídio / Remuneração",
    "Outros"
]

# ===================== FUNÇÕES AUXILIARES =====================

def extrair_texto_pdf(pdf_path: str) -> Optional[str]:
    """
    Extrai texto do PDF com tratamento de erro robusto.
    Versão melhorada com normalização e suporte a OCR (Fase 2).
    """
    try:
        # Usar parser melhorado com suporte a OCR
        texto = parser_pdf.extrair_texto(pdf_path)
        
        if not texto:
            logging.warning("Nenhum texto extraído do PDF")
            return None
        
        # Normalizar texto
        texto_normalizado = normalizador.normalizar(texto)
        
        logging.info(f"Texto extraído e normalizado: {len(texto_normalizado)} caracteres")
        return texto_normalizado
        
    except Exception as e:
        logging.error(f"Erro ao extrair texto do PDF: {e}")
        return None

def buscar_nomeacoes_melhorado(texto: str) -> List[Dict]:
    """
    Busca nomeações usando filtro inteligente e regex avançado.
    Versão melhorada com filtro de palavras-chave.
    """
    nomeacoes = []
    
    if not texto:
        return nomeacoes
    
    # 1. Usar filtro inteligente para encontrar trechos relevantes
    trechos_encontrados = filtro.filtrar_trechos(texto, tamanho_minimo=50)
    
    logging.info(f"Filtro encontrou {len(trechos_encontrados)} trecho(s) relevante(s)")
    
    # 2. Para cada trecho encontrado, buscar nomeações
    for trecho, palavra_chave in trechos_encontrados:
        # Padrões para encontrar nomeações
        padroes = [
            r'(RESOLVE nomear.+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
            r'(Art\. 1º Fica nomead[ao].+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
            r'(PORTARIA.*?nomea[çc][ãa][oõ].+?(?:\.|(?=PORTARIA|Art\.|PALÁCIO|$)))',
        ]
        
        for padrao in padroes:
            matches = re.findall(padrao, trecho, re.DOTALL | re.IGNORECASE)
            for match in matches:
                nomeacao = {
                    'texto_completo': match.strip(),
                    'nome': None,
                    'cargo': None,
                    'unidade': None,
                    'cpf': None,
                    'orgao': 'UNCISAL',
                    'palavra_chave': palavra_chave
                }
                
                # Extrai informações específicas
                nomeacao.update(extrair_detalhes_nomeacao(match))
                
                # Validar se é nomeação válida (deve ter nome)
                if nomeacao['nome']:
                    # Classificar com LLM se disponível (Fase 2)
                    if classificador_llm:
                        try:
                            classificacao = classificador_llm.classificar(match, CATEGORIAS_ATOS)
                            if classificacao:
                                nomeacao['classificacao_llm'] = classificacao
                                nomeacao['tipo_ato'] = classificacao.get('tipo_ato', 'Nomeação')
                        except Exception as e:
                            logging.warning(f"Erro ao classificar com LLM: {e}")
                    
                    nomeacoes.append(nomeacao)
    
    logging.info(f"Total de {len(nomeacoes)} nomeação(ões) encontrada(s)")
    return nomeacoes

def extrair_detalhes_nomeacao(texto: str) -> Dict:
    """
    Extrai detalhes específicos de uma nomeação.
    """
    detalhes = {}
    
    # Extrai nome
    nome_match = re.search(r'(?:nomear|Fica nomead[ao],?)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,})(?:,| para| CPF|\.|$)', texto, re.IGNORECASE)
    if nome_match:
        detalhes['nome'] = nome_match.group(1).strip().title()
    
    # Extrai CPF
    cpf_match = re.search(r'(?:CPF[ /nº]*|inscrit[ao] no CPF/MF sob o nº)\s*([0-9\.\-]+)', texto, re.IGNORECASE)
    if cpf_match:
        detalhes['cpf'] = cpf_match.group(1).strip()
    
    # Extrai cargo
    cargo_match = re.search(r'(?:para exercer o cargo de|para o cargo de|ao cargo de)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç/ \-]+?)(?:,| na | no |\.|$)', texto, re.IGNORECASE)
    if cargo_match:
        detalhes['cargo'] = cargo_match.group(1).strip().title()
    
    # Extrai unidade
    for unidade in UNIDADES_UNCISAL:
        if unidade.lower() in texto.lower():
            detalhes['unidade'] = unidade
            break
    
    return detalhes

def send_telegram_notification(token: str, chat_id: str, message: str) -> bool:
    """
    Envia notificação via Telegram com tratamento de erro.
    """
    if not token or token == 'SEU_TOKEN_AQUI':
        logging.warning("Token do Telegram não configurado")
        return False
    
    url = f'https://api.telegram.org/bot{token}/sendMessage'
    data = {
        'chat_id': chat_id, 
        'text': message, 
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, data=data, timeout=15)
        if response.status_code == 200:
            logging.info('Notificação enviada por Telegram com sucesso')
            return True
        else:
            logging.error(f'Falha ao enviar Telegram: {response.text}')
            return False
    except Exception as e:
        logging.error(f'Erro ao enviar Telegram: {e}')
        return False

def save_execution_data(nomeacoes: List[Dict], pdf_path: str, hash_pdf: str):
    """
    Salva dados da execução para histórico.
    """
    data = {
        'data_execucao': datetime.now().isoformat(),
        'pdf_path': pdf_path,
        'hash_pdf': hash_pdf,
        'nomeacoes_encontradas': len(nomeacoes),
        'nomeacoes': nomeacoes
    }
    
    filename = f"execucao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(DATA_DIR / filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    logging.info(f"Dados da execução salvos em: {filename}")

def create_summary_message(nomeacoes: List[Dict], pdf_path: str) -> str:
    """
    Cria mensagem resumo para notificação.
    """
    if not nomeacoes:
        return None
    
    mensagem = f"🔔 <b>Nova(s) Nomeação(ões) UNCISAL Encontrada(s)!</b>\n\n"
    mensagem += f"📄 PDF: {Path(pdf_path).name}\n"
    mensagem += f"📊 Total: {len(nomeacoes)} nomeação(ões)\n\n"
    
    for i, nomeacao in enumerate(nomeacoes, 1):
        mensagem += f"<b>{i}. {nomeacao.get('nome', 'Nome não encontrado')}</b>\n"
        if nomeacao.get('cargo'):
            mensagem += f"   Cargo: {nomeacao['cargo']}\n"
        if nomeacao.get('unidade'):
            mensagem += f"   Unidade: {nomeacao['unidade']}\n"
        mensagem += "\n"
    
    return mensagem

def monitorar_doeal_automatico():
    """
    Função principal de monitoramento com melhorias do ROBO 2.
    """
    logging.info("=" * 60)
    logging.info("INICIANDO MONITORAMENTO AUTOMÁTICO DOE/AL - UNCISAL")
    logging.info("Versão Melhorada com funcionalidades do ROBO 2")
    logging.info("=" * 60)
    
    try:
        # 1. Usar coletor melhorado para descobrir e baixar PDF
        data_hoje = datetime.now().date()
        resultado = coletor.baixar_pdf(data_hoje)
        
        if not resultado:
            logging.warning("Nenhum PDF encontrado para hoje")
            return
        
        pdf_path, hash_pdf = resultado
        
        logging.info(f"PDF baixado: {pdf_path}")
        logging.info(f"Hash SHA-256: {hash_pdf[:16]}...")
        
        # 2. Extrair texto com normalização
        texto = extrair_texto_pdf(pdf_path)
        
        if not texto:
            logging.error("Não foi possível extrair texto do PDF")
            return
        
        # 3. Buscar nomeações com filtro inteligente
        nomeacoes = buscar_nomeacoes_melhorado(texto)
        
        # 4. Salvar dados da execução
        save_execution_data(nomeacoes, pdf_path, hash_pdf)
        
        # 5. Enviar notificação se houver nomeações
        if nomeacoes:
            mensagem = create_summary_message(nomeacoes, pdf_path)
            if mensagem:
                send_telegram_notification(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, mensagem)
                
                # Salvar notificação em arquivo
                notificacao_file = Path('notificacoes') / f"notificacao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                notificacao_file.parent.mkdir(exist_ok=True)
                with open(notificacao_file, 'w', encoding='utf-8') as f:
                    f.write(mensagem)
        else:
            logging.info("Nenhuma nomeação encontrada hoje")
        
        logging.info("Monitoramento concluído com sucesso!")
        
    except Exception as e:
        logging.error(f"Erro durante monitoramento: {e}", exc_info=True)

if __name__ == "__main__":
    monitorar_doeal_automatico()

