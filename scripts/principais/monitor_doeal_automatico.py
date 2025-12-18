# -*- coding: utf-8 -*-
"""
Script automatizado para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas (DOE/AL).
Versão melhorada com automação diária, tratamento de erros robusto e URLs atualizadas.
Agora atualizado para trabalhar com IDs sequenciais: 50890, 50891, 50892...
Sistema PROATIVO: testa IDs futuros para encontrar novos diários.
"""

import os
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

# Desabilita avisos de SSL para URLs problemáticas
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===================== CONFIGURAÇÕES =====================
# Telegram
TELEGRAM_TOKEN = 'SEU_TOKEN_AQUI'  # Coloque seu token do bot
TELEGRAM_CHAT_ID = 'SEU_CHAT_ID_AQUI'  # Coloque seu chat_id

# E-mail (opcional)
EMAIL_FROM = 'seu@email.com'
EMAIL_TO = 'destino@email.com'
EMAIL_PASS = 'sua_senha'
SMTP_SERVER = 'smtp.seuprovedor.com'
SMTP_PORT = 587

# URLs atualizadas do DOE/AL - IDs sequenciais
DOEAL_URLS = [
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890',  # ID base conhecido
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50891',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50892',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50893',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50894',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50895',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50896',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50897',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50898',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50899',  # Próximo ID
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50900',  # Próximo ID
]

# ID mais recente conhecido: 50892 (29/07/2025)
# Próximos IDs a testar: 50893, 50894, 50895... até 50902 (10 números acima)
# Padrão de URL: https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id}

# Palavras-chave para busca
KEYWORDS = [
    r'Nomear',
    r'nomea[çc][ãa][oõ]',
    r'nomea[çc][aã]o',
    r'nomea[çc]ao',
    r'UNCISAL',
    r'Uncisal',
    r'PORTARIA',
    r'concurso',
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

# Configurações de pasta
PDF_DIR = Path('pdfs_doeal')
LOG_DIR = Path('logs')
DATA_DIR = Path('data')

# Configuração de retry
MAX_RETRIES = 3
RETRY_DELAY = 5  # segundos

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

# ===================== FUNÇÕES AUXILIARES =====================

def descobrir_id_mais_recente() -> Optional[int]:
    """
    Descobre o ID mais recente do DOE/AL testando sequencialmente.
    Sistema PROATIVO: testa IDs futuros para encontrar novos diários.
    """
    logging.info("Descobrindo ID mais recente do DOE/AL (sistema proativo)...")
    
    # ID base conhecido (último confirmado)
    id_base = 50892
    
    # Testa IDs em ordem crescente (futuros) - até 10 números acima
    for offset in range(1, 11):  # Testa 50893 até 50902
        id_teste = id_base + offset
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        try:
            response = requests.head(url, timeout=10, verify=False)
            if response.status_code == 200:
                logging.info(f"Novo ID encontrado: {id_teste}")
                return id_teste
        except Exception as e:
            logging.warning(f"Erro ao testar ID {id_teste}: {e}")
            continue
    
    logging.info("Nenhum novo ID encontrado, usando último conhecido: 50892")
    return id_base  # Retorna o último conhecido se não encontrar novos

def testar_faixa_ids_proativa():
    """
    Testa uma faixa de IDs de forma proativa (futuros).
    """
    logging.info("Testando IDs futuros de forma proativa...")
    
    # ID base conhecido
    id_base = 50892
    
    # Testa IDs futuros (até 10 números acima)
    ids_funcionais = []
    
    for offset in range(1, 11):  # 50893 até 50902
        id_teste = id_base + offset
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        try:
            response = requests.head(url, timeout=10, verify=False)
            if response.status_code == 200:
                logging.info(f"ID futuro funcional: {id_teste}")
                ids_funcionais.append(id_teste)
        except Exception as e:
            logging.warning(f"ID futuro não funcional: {id_teste}")
    
    return ids_funcionais

def get_latest_doeal_url() -> Optional[str]:
    """
    Tenta obter a URL mais recente do DOE/AL.
    Sistema PROATIVO: primeiro tenta IDs futuros, depois usa IDs conhecidos.
    """
    # Tenta descobrir ID mais recente (proativo)
    id_recente = descobrir_id_mais_recente()
    if id_recente:
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_recente}'
        logging.info(f"URL mais recente descoberta: {url}")
        return url
    
    # Se não conseguir descobrir, usa URLs conhecidas
    for url in DOEAL_URLS:
        try:
            response = requests.head(url, timeout=10, verify=False)
            if response.status_code == 200:
                logging.info(f"URL válida encontrada: {url}")
                return url
        except Exception as e:
            logging.warning(f"URL não acessível: {url} - Erro: {e}")
            continue
    
    logging.error("Nenhuma URL do DOE/AL está acessível")
    return None

def download_pdf_with_retry(url: str, filename: str) -> Optional[str]:
    """
    Baixa PDF com retry automático em caso de falha.
    """
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, timeout=30, verify=False)
            if response.status_code == 200:
                pdf_path = PDF_DIR / filename
                with open(pdf_path, 'wb') as f:
                    f.write(response.content)
                logging.info(f"PDF baixado com sucesso: {filename}")
                return str(pdf_path)
            else:
                logging.warning(f"Tentativa {attempt + 1}: HTTP {response.status_code} para {url}")
        except Exception as e:
            logging.warning(f"Tentativa {attempt + 1} falhou: {e}")
        
        if attempt < MAX_RETRIES - 1:
            time.sleep(RETRY_DELAY)
    
    logging.error(f"Falha ao baixar PDF após {MAX_RETRIES} tentativas")
    return None

def extract_text_from_pdf(pdf_path: str) -> List[str]:
    """
    Extrai texto do PDF com tratamento de erro robusto.
    """
    try:
        lines = []
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    text = page.extract_text()
                    if text:
                        lines.extend(text.splitlines())
                except Exception as e:
                    logging.warning(f"Erro ao extrair página {page_num + 1}: {e}")
                    continue
        
        logging.info(f"Texto extraído com sucesso: {len(lines)} linhas")
        return lines
    except Exception as e:
        logging.error(f"Erro ao extrair texto do PDF: {e}")
        return []

def search_keywords_in_text(lines: List[str], keywords: List[str]) -> List[str]:
    """
    Busca palavras-chave no texto extraído.
    """
    found_lines = []
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    
    for line in lines:
        if pattern.search(line):
            found_lines.append(line.strip())
    
    logging.info(f"Encontradas {len(found_lines)} linhas com palavras-chave")
    return found_lines

def extract_nomeacoes_avancado(texto_completo: str) -> List[Dict]:
    """
    Extrai nomeações de forma avançada usando regex.
    """
    nomeacoes = []
    
    # Padrões para encontrar nomeações
    padroes = [
        r'(RESOLVE nomear.+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
        r'(Art\. 1º Fica nomead[ao].+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
    ]
    
    for padrao in padroes:
        matches = re.findall(padrao, texto_completo, re.DOTALL | re.IGNORECASE)
        for match in matches:
            nomeacao = {
                'texto_completo': match.strip(),
                'nome': None,
                'cargo': None,
                'unidade': None,
                'cpf': None,
                'orgao': 'UNCISAL'
            }
            
            # Extrai informações específicas
            nomeacao.update(extrair_detalhes_nomeacao(match))
            nomeacoes.append(nomeacao)
    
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
    unidade_match = re.search(r'(?:da|do|na|no)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç/ \-]{5,})(?:,|\.|$)', texto, re.IGNORECASE)
    if unidade_match:
        detalhes['unidade'] = unidade_match.group(1).strip().title()
    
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

def save_execution_data(nomeacoes: List[Dict], pdf_url: str, pdf_path: str):
    """
    Salva dados da execução para histórico.
    """
    data = {
        'data_execucao': datetime.now().isoformat(),
        'pdf_url': pdf_url,
        'pdf_path': pdf_path,
        'nomeacoes_encontradas': len(nomeacoes),
        'nomeacoes': nomeacoes
    }
    
    filename = f"execucao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(DATA_DIR / filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    logging.info(f"Dados da execução salvos em: {filename}")

def create_summary_message(nomeacoes: List[Dict], pdf_url: str) -> str:
    """
    Cria mensagem resumida para notificação.
    """
    if not nomeacoes:
        return "📋 **Monitoramento DOE/AL**\n\nNenhuma nomeação da UNCISAL encontrada no diário de hoje."
    
    message = f"📋 **Monitoramento DOE/AL**\n\n"
    message += f"🔍 **{len(nomeacoes)} nomeação(ões) encontrada(s)**\n\n"
    
    for i, nomeacao in enumerate(nomeacoes, 1):
        message += f"**Nomeação {i}:**\n"
        if nomeacao.get('nome'):
            message += f"👤 Nome: {nomeacao['nome']}\n"
        if nomeacao.get('cargo'):
            message += f"💼 Cargo: {nomeacao['cargo']}\n"
        if nomeacao.get('unidade'):
            message += f"🏥 Unidade: {nomeacao['unidade']}\n"
        if nomeacao.get('cpf'):
            message += f"🆔 CPF: {nomeacao['cpf']}\n"
        message += "\n"
    
    message += f"📄 **PDF:** {pdf_url}\n"
    message += f"⏰ **Verificado em:** {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    
    return message

# ===================== FLUXO PRINCIPAL =====================

def main():
    """
    Função principal do monitoramento.
    """
    logging.info("=== INICIANDO MONITORAMENTO DOE/AL (SISTEMA PROATIVO) ===")
    
    try:
        # 1. Obtém URL mais recente do DOE/AL (proativo)
        pdf_url = get_latest_doeal_url()
        if not pdf_url:
            logging.error("Não foi possível obter URL do DOE/AL")
            return
        
        # 2. Gera nome do arquivo baseado na data
        hoje = datetime.now()
        filename = f"DOEAL_{hoje.strftime('%Y-%m-%d')}.pdf"
        
        # 3. Baixa o PDF
        pdf_path = download_pdf_with_retry(pdf_url, filename)
        if not pdf_path:
            logging.error("Falha ao baixar PDF")
            return
        
        # 4. Extrai texto do PDF
        lines = extract_text_from_pdf(pdf_path)
        if not lines:
            logging.error("Nenhum texto extraído do PDF")
            return
        
        # 5. Busca palavras-chave
        texto_completo = ' '.join(lines)
        linhas_encontradas = search_keywords_in_text(lines, KEYWORDS)
        
        # 6. Extrai nomeações de forma avançada
        nomeacoes = extract_nomeacoes_avancado(texto_completo)
        
        # 7. Salva dados da execução
        save_execution_data(nomeacoes, pdf_url, pdf_path)
        
        # 8. Cria e envia notificação
        message = create_summary_message(nomeacoes, pdf_url)
        
        # Envia por Telegram
        if TELEGRAM_TOKEN and TELEGRAM_TOKEN != 'SEU_TOKEN_AQUI':
            send_telegram_notification(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, message)
        
        # Salva resultado em arquivo de texto
        with open('nomeacoes_resultado.txt', 'w', encoding='utf-8') as f:
            f.write(f"Monitoramento DOE/AL - {hoje.strftime('%d/%m/%Y %H:%M')}\n")
            f.write(f"PDF: {pdf_url}\n\n")
            if nomeacoes:
                for i, nomeacao in enumerate(nomeacoes, 1):
                    f.write(f"Nomeação {i}:\n")
                    f.write(f"Texto: {nomeacao['texto_completo']}\n")
                    if nomeacao.get('nome'):
                        f.write(f"Nome: {nomeacao['nome']}\n")
                    if nomeacao.get('cargo'):
                        f.write(f"Cargo: {nomeacao['cargo']}\n")
                    if nomeacao.get('unidade'):
                        f.write(f"Unidade: {nomeacao['unidade']}\n")
                    f.write("\n")
            else:
                f.write("Nenhuma nomeação encontrada.\n")
        
        logging.info("=== MONITORAMENTO CONCLUÍDO COM SUCESSO ===")
        
    except Exception as e:
        logging.error(f"Erro crítico no monitoramento: {e}")
        # Envia notificação de erro
        error_message = f"❌ **Erro no Monitoramento DOE/AL**\n\nErro: {str(e)}\n\n⏰ {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        if TELEGRAM_TOKEN and TELEGRAM_TOKEN != 'SEU_TOKEN_AQUI':
            send_telegram_notification(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, error_message)

if __name__ == '__main__':
    main() 