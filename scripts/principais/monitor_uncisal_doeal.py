# -*- coding: utf-8 -*-
"""
Script para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas (DOE/AL).
Requisitos:
1. Baixa o PDF do DOE/AL do dia atual, ou do dia anterior se o atual não estiver disponível.
2. Extrai texto do PDF usando pdfplumber.
3. Busca palavras-chave: 'UNCISAL', 'nomeação', 'PORTARIA', 'concurso'.
4. Se encontrar, envia notificação por Telegram ou e-mail, com as linhas encontradas e o link do PDF.
5. Se não encontrar, registra no log e não envia notificação.
6. Salva PDFs em pasta organizada por data.
7. Usa requests, datetime, pdfplumber, re, logging, os/pathlib, python-telegram-bot ou smtplib.
8. Variáveis configuráveis no topo do código.
9. Código comentado de forma didática.
10. Otimizado para rodar diariamente via agendamento.
"""

import os
import re
import logging
import requests
import pdfplumber
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

# ===================== CONFIGURAÇÕES =====================
# Telegram
TELEGRAM_TOKEN = 'SEU_TOKEN_AQUI'  # Coloque seu token do bot
TELEGRAM_CHAT_ID = 'SEU_CHAT_ID_AQUI'  # Coloque seu chat_id
# E-mail (opcional, se não usar Telegram)
EMAIL_FROM = 'seu@email.com'
EMAIL_TO = 'destino@email.com'
EMAIL_PASS = 'sua_senha'
SMTP_SERVER = 'smtp.seuprovedor.com'
SMTP_PORT = 587
# Palavras-chave para busca (abrangente para nomeações)
KEYWORDS = [
    r'Nomear',
    r'nomea[çc][ãa][oõ]',
    r'nomea[çc][aã]o',
    r'nomea[çc]ao',
    r'nomea[çc][ãa]O',
    r'nomea[çc][ãa]O',
    r'nomea[çc][ãa]o',
    r'nomea[çc][ãa]O',
    r'nomea[çc][ãa]o',
    r'nomea[çc][ãa]O',
    r'nomea[çc][ãa]o',
    r'nomea[çc][ãa]O',
    r'nomeação',
    r'nomeaçao',
    r'nomeacao',
    r'nomeaçâo',
    r'nomeaçãO',
]
# Lista de unidades para agrupar nomeações (adicione/edite conforme necessário)
UNIDADES = [
    'Hospital Portugal Ramalho',
    'Hospital Escola Dr. Helvio Auto',
    'Unidade de Emergência',
    'Escola Técnica de Saúde',
    'UNCISAL',
    'Maternidade Escola Santa Mônica',
    'Hospital Universitário',
    'Hospital Escola',
    # Adicione outras variações conforme necessário
]
# Pasta para salvar PDFs
PDF_DIR = Path('pdfs_doeal')
# URL base do DOE/AL
DOEAL_BASE_URL = 'https://www.imprensaoficialal.com.br/wp-content/uploads/diario_oficial/'
PDF_URL_DIRETO = 'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/viewPdf/27411'  # Link fornecido para teste
# =========================================================

# Configuração do logging
logging.basicConfig(
    filename='monitor_uncisal.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# ===================== FUNÇÕES AUXILIARES =====================
def get_pdf_url(date: datetime) -> str:
    """Monta a URL do PDF do DOE/AL para a data fornecida."""
    data_str = date.strftime('%d-%m-%Y')
    return f"{DOEAL_BASE_URL}{data_str}.pdf"

def download_pdf(date: datetime) -> (str, str):
    """Tenta baixar o PDF do DOE/AL para a data fornecida. Retorna caminho local e URL."""
    url = get_pdf_url(date)
    PDF_DIR.mkdir(exist_ok=True)
    pdf_path = PDF_DIR / f"DOEAL_{date.strftime('%Y-%m-%d')}.pdf"
    try:
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            with open(pdf_path, 'wb') as f:
                f.write(resp.content)
            logging.info(f"PDF baixado: {url}")
            return str(pdf_path), url
        else:
            logging.warning(f"PDF não encontrado para {date.strftime('%Y-%m-%d')}: {url}")
            return None, url
    except Exception as e:
        logging.error(f"Erro ao baixar PDF: {e}")
        return None, url

def extract_text_from_pdf(pdf_path: str) -> List[str]:
    """Extrai o texto de todas as páginas do PDF e retorna como lista de linhas."""
    lines = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    lines.extend(text.splitlines())
        logging.info(f"Texto extraído de {pdf_path}")
    except Exception as e:
        logging.error(f"Erro ao extrair texto do PDF: {e}")
    return lines

def search_keywords(lines: List[str], keywords: List[str]) -> List[str]:
    """Busca as palavras-chave nas linhas extraídas do PDF."""
    found = []
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    for line in lines:
        if pattern.search(line):
            found.append(line)
    return found

def extrair_unidade_da_linha(linha):
    """
    Tenta extrair o nome da unidade de uma linha de nomeação usando padrões comuns.
    Retorna a unidade encontrada ou 'Unidade não identificada'.
    """
    import re
    # Padrões comuns: 'na UNIDADE', 'no UNIDADE', 'para UNIDADE', 'na Unidade ...', etc
    padroes = [
        r'na ([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
        r'no ([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
        r'para ([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
        r'na ([Uu]nidade [A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
        r'no ([Uu]nidade [A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
        r'para ([Uu]nidade [A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})',
    ]
    for padrao in padroes:
        m = re.search(padrao, linha)
        if m:
            unidade = m.group(1).strip().rstrip('.')
            # Limpa possíveis cargos ou palavras extras
            unidade = re.split(r' cargo| função|,|\.| de | do | da ', unidade)[0].strip()
            return unidade
    return 'Unidade não identificada'

def agrupar_nomeacoes_por_unidade_auto(linhas_nomeacoes):
    """
    Agrupa as linhas de nomeação por unidade extraída automaticamente.
    Retorna um dicionário {unidade: [linhas]}
    """
    agrupadas = {}
    for linha in linhas_nomeacoes:
        unidade = extrair_unidade_da_linha(linha)
        if unidade not in agrupadas:
            agrupadas[unidade] = []
        agrupadas[unidade].append(linha)
    return agrupadas

def extrair_nome_e_unidade(linha):
    """
    Extrai o nome da pessoa e a unidade de uma linha de nomeação.
    Retorna (nome, unidade) ou (None, 'Unidade não identificada')
    """
    import re
    # Padrão: Nomear NOME [para|ao|no|na|...] ... [na|no|para] UNIDADE
    nome = None
    unidade = 'Unidade não identificada'
    # Extrai nome após 'Nomear'
    m_nome = re.search(r'Nomear ([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,})', linha)
    if m_nome:
        nome = m_nome.group(1).strip().title()
    # Extrai unidade após 'na', 'no', 'para', etc
    m_unidade = re.search(r'(?:na|no|para|ao|à) ([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç ]{3,})', linha)
    if m_unidade:
        unidade = m_unidade.group(1).strip().rstrip('.')
        unidade = re.split(r' cargo| função|,|\.| de | do | da ', unidade)[0].strip()
    return nome, unidade

def agrupar_nomeacoes_nomear(linhas_nomeacoes):
    """
    Agrupa as nomeações por unidade, listando os nomes nomeados.
    Retorna {unidade: [nomes]}
    """
    agrupadas = {}
    for linha in linhas_nomeacoes:
        nome, unidade = extrair_nome_e_unidade(linha)
        if unidade not in agrupadas:
            agrupadas[unidade] = []
        if nome:
            agrupadas[unidade].append(nome)
        else:
            agrupadas[unidade].append(linha)  # Se não extrair nome, salva linha inteira
    return agrupadas

def extrair_blocos_nomeacao(linhas):
    """
    Agrupa blocos de nomeação: junta linhas consecutivas a partir de 'nomear'/'Nomear' até a próxima ocorrência ou separador.
    Retorna lista de blocos de nomeação (strings).
    """
    blocos = []
    bloco_atual = []
    dentro_bloco = False
    for linha in linhas:
        if re.search(r'nomear', linha, re.IGNORECASE):
            if bloco_atual:
                blocos.append(' '.join(bloco_atual).strip())
                bloco_atual = []
            dentro_bloco = True
        if dentro_bloco:
            bloco_atual.append(linha.strip())
            # Heurística: termina bloco se linha termina com ponto final ou contém 'CPF' (fim típico de nomeação)
            if linha.strip().endswith('.') or 'CPF' in linha:
                blocos.append(' '.join(bloco_atual).strip())
                bloco_atual = []
                dentro_bloco = False
    # Adiciona último bloco se sobrou
    if bloco_atual:
        blocos.append(' '.join(bloco_atual).strip())
    return blocos

def extrair_nome_cargo_unidade(bloco):
    """
    Extrai nome, cargo e unidade de um bloco de nomeação.
    Retorna (nome, cargo, unidade).
    """
    import re
    nome = cargo = unidade = None
    # Extrai nome após 'nomear' até vírgula, 'para', 'CPF', '–', etc
    m_nome = re.search(r'nomear\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,})(?:,| para| –| CPF|\.|$)', bloco, re.IGNORECASE)
    if m_nome:
        nome = m_nome.group(1).strip().title()
    # Extrai cargo após 'para exercer o cargo de', 'para o cargo de', 'ao cargo de', etc
    m_cargo = re.search(r'(?:para exercer o cargo de|para o cargo de|ao cargo de|ao cargo|para o cargo|para exercer o cargo)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç \-]+?)(?:,| na | no | na unidade | na secretaria |\.|$)', bloco, re.IGNORECASE)
    if m_cargo:
        cargo = m_cargo.group(1).strip().title()
    # Extrai unidade após 'na', 'no', 'na unidade', 'na secretaria', etc
    m_unidade = re.search(r'(?:na|no|na unidade|na secretaria)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç \-]+?)(?:,|\.|$)', bloco, re.IGNORECASE)
    if m_unidade:
        unidade = m_unidade.group(1).strip().title()
    return nome, cargo, unidade

def send_telegram_notification(token: str, chat_id: str, message: str) -> bool:
    """Envia notificação via Telegram."""
    url = f'https://api.telegram.org/bot{token}/sendMessage'
    data = {'chat_id': chat_id, 'text': message, 'parse_mode': 'HTML'}
    try:
        resp = requests.post(url, data=data, timeout=15)
        if resp.status_code == 200:
            logging.info('Notificação enviada por Telegram.')
            return True
        else:
            logging.error(f'Falha ao enviar Telegram: {resp.text}')
            return False
    except Exception as e:
        logging.error(f'Erro ao enviar Telegram: {e}')
        return False

def send_email_notification(subject: str, body: str) -> bool:
    """Envia notificação por e-mail (opcional, requer configuração SMTP)."""
    import smtplib
    from email.mime.text import MIMEText
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject
    msg['From'] = EMAIL_FROM
    msg['To'] = EMAIL_TO
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_PASS)
            server.sendmail(EMAIL_FROM, [EMAIL_TO], msg.as_string())
        logging.info('Notificação enviada por e-mail.')
        return True
    except Exception as e:
        logging.error(f'Erro ao enviar e-mail: {e}')
        return False

def baixar_pdf_direto(url, nome_arquivo):
    """Baixa o PDF de uma URL direta e salva localmente."""
    PDF_DIR.mkdir(exist_ok=True)
    pdf_path = PDF_DIR / nome_arquivo
    try:
        resp = requests.get(url, timeout=60)
        if resp.status_code == 200:
            with open(pdf_path, 'wb') as f:
                f.write(resp.content)
            logging.info(f"PDF baixado: {url}")
            return str(pdf_path), url
        else:
            logging.error(f"PDF não encontrado: {url}")
            return None, url
    except Exception as e:
        logging.error(f"Erro ao baixar PDF direto: {e}")
        return None, url

def extrair_blocos_nomeacao_avancado(linhas):
    """
    Agrupa blocos de nomeação por padrões típicos (RESOLVE nomear, Art. 1º Fica nomeada(o)).
    Junta linhas até ponto final, 'Art. 2º', ou 'PALÁCIO ...'.
    """
    blocos = []
    bloco_atual = []
    dentro_bloco = False
    for linha in linhas:
        l = linha.strip()
        if re.search(r'(RESOLVE nomear|Art\. 1º Fica nomead[ao])', l, re.IGNORECASE):
            if bloco_atual:
                blocos.append(' '.join(bloco_atual).strip())
                bloco_atual = []
            dentro_bloco = True
        if dentro_bloco:
            bloco_atual.append(l)
            if l.endswith('.') or re.search(r'(Art\. 2º|PALÁCIO REPÚBLICA DOS PALMARES)', l):
                blocos.append(' '.join(bloco_atual).strip())
                bloco_atual = []
                dentro_bloco = False
    if bloco_atual:
        blocos.append(' '.join(bloco_atual).strip())
    return blocos

def extrair_blocos_nomeacao_multilinha(texto):
    """
    Extrai blocos de nomeação do texto contínuo usando regex multi-linha.
    Cada bloco vai de 'RESOLVE nomear' ou 'Art. 1º Fica nomead[ao]' até próximo separador.
    """
    import re
    # Padrão para pegar nomeações completas, mesmo com quebras de linha
    padrao = re.compile(r'(RESOLVE nomear.+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO REPÚBLICA DOS PALMARES|$)))', re.DOTALL|re.IGNORECASE)
    blocos = padrao.findall(texto)
    # Também pega nomeações do tipo 'Art. 1º Fica nomeada(o) ...'
    padrao_art = re.compile(r'(Art\. 1º Fica nomead[ao].+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO REPÚBLICA DOS PALMARES|$)))', re.DOTALL|re.IGNORECASE)
    blocos += padrao_art.findall(texto)
    return [b.replace('\n', ' ').replace('  ', ' ').strip() for b in blocos if len(b.strip()) > 20]

def extrair_nome_cpf_cargo_unidade_orgao(bloco):
    """
    Extrai nome, CPF, cargo, unidade e órgão de um bloco de nomeação.
    """
    import re
    nome = cpf = cargo = unidade = orgao = None
    # Nome: após 'nomear' ou 'Fica nomeada(o),' até 'CPF' ou 'para exercer o cargo' ou vírgula
    m_nome = re.search(r'(?:nomear|Fica nomead[ao],?)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,})(?:,| para| CPF|\.|$)', bloco, re.IGNORECASE)
    if m_nome:
        nome = m_nome.group(1).strip().title()
    # CPF: após 'CPF' ou 'inscrita no CPF/MF sob o nº'
    m_cpf = re.search(r'(?:CPF[ /nº]*|inscrit[ao] no CPF/MF sob o nº)\s*([0-9\.\-]+)', bloco, re.IGNORECASE)
    if m_cpf:
        cpf = m_cpf.group(1).strip()
    # Cargo: após 'para exercer o cargo de', 'para o cargo de', etc
    m_cargo = re.search(r'(?:para exercer o cargo de|para o cargo de|ao cargo de|ao cargo|para o cargo|para exercer o cargo)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç/ \-]+?)(?:,| na | no | da | do |\.|$)', bloco, re.IGNORECASE)
    if m_cargo:
        cargo = m_cargo.group(1).strip().title()
    # Unidade: após 'da ', 'do ', 'na ', 'no ', seguido de nome de órgão
    m_unidade = re.search(r'(?:da|do|na|no) ([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç/ \-]{5,})(?:,|\.|$)', bloco, re.IGNORECASE)
    if m_unidade:
        unidade = m_unidade.group(1).strip().title()
    # Órgão: se bloco contém 'UNCISAL', marcar como UNCISAL, senão tentar extrair da unidade
    if unidade and 'Uncisal' in unidade:
        orgao = 'UNCISAL'
    elif 'UNCISAL' in bloco.upper():
        orgao = 'UNCISAL'
    elif unidade:
        orgao = unidade
    else:
        orgao = 'Não identificado'
    return nome, cpf, cargo, unidade, orgao

# ===================== FLUXO PRINCIPAL =====================
def main():
    # 1. Baixa o PDF do link fornecido
    pdf_path, pdf_url = baixar_pdf_direto(PDF_URL_DIRETO, 'DOEAL_21-07-2025.pdf')
    if not pdf_path:
        logging.error('PDF não encontrado no link fornecido.')
        return
    # 2. Extrai texto do PDF
    lines = extract_text_from_pdf(pdf_path)
    if not lines:
        logging.error('Nenhum texto extraído do PDF.')
        return
    # 3. Junta todas as linhas em um texto contínuo
    texto = ' '.join(lines)
    # 4. Extrai blocos de nomeação robustos
    blocos_nomeacao = extrair_blocos_nomeacao_multilinha(texto)
    # 5. Para cada bloco, extrai nome, CPF, cargo, unidade e órgão
    if blocos_nomeacao:
        body = f"PDF: {pdf_url}\n\n"
        for i, bloco in enumerate(blocos_nomeacao, 1):
            nome, cpf, cargo, unidade, orgao = extrair_nome_cpf_cargo_unidade_orgao(bloco)
            body += f"Nomeação {i}:\n"
            if nome:
                body += f"Nome: {nome}\n"
            if cpf:
                body += f"CPF: {cpf}\n"
            if cargo:
                body += f"Cargo: {cargo}\n"
            if unidade:
                body += f"Unidade: {unidade}\n"
            if orgao:
                body += f"Órgão: {orgao}\n"
            body += f"Bloco: {bloco}\n\n"
        with open('nomeacoes_resultado.txt', 'w', encoding='utf-8') as f:
            f.write(body)
        print('Resultado salvo em nomeacoes_resultado.txt')
    else:
        logging.info('Nenhuma nomeação encontrada no PDF do link fornecido.')

if __name__ == '__main__':
    main() 