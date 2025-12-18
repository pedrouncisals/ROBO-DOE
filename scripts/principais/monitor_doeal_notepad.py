# -*- coding: utf-8 -*-
"""
Monitor DOE/AL - UNCISAL
Versão com notificação via Notepad
"""

import requests
import pdfplumber
import re
import logging
import json
import subprocess
from datetime import datetime
from pathlib import Path
import urllib3

# Desabilitar avisos SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===================== CONFIGURAÇÕES =====================
# Configurações de notificação via notepad
NOTIFICACAO_VIA_NOTEPAD = True
ABRIR_NOTEPAD_AUTOMATICAMENTE = True

# Configurações de diretórios
PDFS_DIR = Path('pdfs_doeal')
LOGS_DIR = Path('logs')
DATA_DIR = Path('data')
NOTIFICACOES_DIR = Path('notificacoes')

# Criar diretórios se não existirem
PDFS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
NOTIFICACOES_DIR.mkdir(exist_ok=True)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / 'monitor_doeal.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# URLs do DOE/AL para tentar
DOEAL_URLS = [
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50878',  # ID do dia 23/07
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50879',  # ID do dia 23/07
    'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890',  # ID mais recente
]

# ID base atualizado
ULTIMO_ID_CONHECIDO = 50878  # ID do dia 23/07 com nomeações

def descobrir_id_mais_recente() -> str:
    """
    Descobre o ID mais recente do DOE/AL testando sequencialmente.
    Sistema PROATIVO: testa IDs futuros para encontrar novos diários.
    """
    logging.info("Descobrindo ID mais recente do DOE/AL (sistema proativo)...")
    id_base = ULTIMO_ID_CONHECIDO  # Last confirmed ID
    for offset in range(1, 11):  # Tests 50893 up to 50902
        id_teste = id_base + offset
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        try:
            response = requests.head(url, timeout=10, verify=False)
            if response.status_code == 200:
                logging.info(f"Novo ID encontrado: {id_teste}")
                return url
        except Exception as e:
            logging.warning(f"Erro ao testar ID {id_teste}: {e}")
            continue
    logging.info("Nenhum novo ID encontrado, usando último conhecido: 50892")
    return f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_base}'

def get_latest_doeal_url() -> str:
    """
    Obtém a URL mais recente do DOE/AL.
    Primeiro tenta descobrir IDs futuros, depois usa URLs conhecidas.
    """
    # Tentar descobrir ID mais recente
    try:
        url_recente = descobrir_id_mais_recente()
        if url_recente:
            return url_recente
    except Exception as e:
        logging.warning(f"Erro ao descobrir ID recente: {e}")
    
    # Tentar URLs conhecidas
    for url in DOEAL_URLS:
        try:
            response = requests.head(url, timeout=10, verify=False)
            if response.status_code == 200:
                logging.info(f"URL funcional encontrada: {url}")
                return url
        except Exception as e:
            logging.warning(f"Erro ao testar URL {url}: {e}")
            continue
    
    # Fallback para primeira URL
    logging.warning("Nenhuma URL funcional encontrada, usando fallback")
    return DOEAL_URLS[0]

def download_pdf_with_retry(url: str, max_retries: int = 3) -> str:
    """
    Baixa PDF com retry automático.
    """
    for attempt in range(max_retries):
        try:
            logging.info(f"Tentativa {attempt + 1} de baixar PDF: {url}")
            response = requests.get(url, timeout=30, verify=False)
            
            if response.status_code == 200:
                # Gerar nome do arquivo baseado na data
                hoje = datetime.now()
                filename = f"DOEAL_{hoje.strftime('%Y%m%d_%H%M%S')}.pdf"
                pdf_path = PDFS_DIR / filename
                
                with open(pdf_path, 'wb') as f:
                    f.write(response.content)
                
                logging.info(f"PDF baixado com sucesso: {pdf_path}")
                return str(pdf_path)
            else:
                logging.warning(f"HTTP {response.status_code} para {url}")
                
        except Exception as e:
            logging.error(f"Erro na tentativa {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(2)  # Esperar 2 segundos antes de tentar novamente
    
    raise Exception(f"Falha ao baixar PDF após {max_retries} tentativas")

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extrai texto do PDF com tratamento de erro por página.
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            total_paginas = len(pdf.pages)
            
            for i, pagina in enumerate(pdf.pages, 1):
                try:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_completo += texto_pagina + "\n"
                    logging.info(f"Página {i}/{total_paginas} processada")
                except Exception as e:
                    logging.warning(f"Erro ao processar página {i}: {e}")
                    continue
            
            return texto_completo
            
    except Exception as e:
        logging.error(f"Erro ao abrir PDF {pdf_path}: {e}")
        return ""

def extract_nomeacoes_avancado(texto: str) -> list:
    """
    Extrai nomeações da UNCISAL usando padrões mais específicos.
    """
    nomeacoes = []
    
    # Padrões atualizados baseados nos resultados reais encontrados
    padroes = [
        # Padrão principal: RESOLVE nomear [NOME], CPF nº [CPF]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
        
        # Padrão: [NOME], CPF nº [CPF]
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
        
        # Padrão: CPF nº [CPF], [NOME]
        r'CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
        
        # Padrão: RESOLVE nomear [NOME]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
        
        # Padrão: nomear [NOME]
        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
    ]
    
    for padrao in padroes:
        matches = re.finditer(padrao, texto, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            grupos = match.groups()
            
            # Determinar qual grupo é nome e qual é CPF
            if len(grupos) >= 2:
                if grupos[0].isdigit() or '.' in grupos[0]:
                    # Primeiro grupo é CPF
                    cpf = grupos[0]
                    nome = grupos[1] if len(grupos) > 1 else "Nome não encontrado"
                else:
                    # Primeiro grupo é nome
                    nome = grupos[0]
                    cpf = grupos[1] if len(grupos) > 1 else "CPF não encontrado"
            else:
                # Apenas nome
                nome = grupos[0] if grupos else "Nome não encontrado"
                cpf = "CPF não encontrado"
            
            # Filtrar nomes válidos (pelo menos 3 palavras e sem palavras estranhas)
            palavras_nome = nome.split()
            if (len(palavras_nome) >= 3 and 
                all(len(palavra) > 2 for palavra in palavras_nome) and
                not any(palavra.lower() in ['que', 'para', 'com', 'dos', 'das', 'de', 'da', 'do', 'e', 'o', 'a', 'em', 'no', 'na', 'por', 'sem', 'sob', 'sobre', 'entre', 'contra', 'desde', 'até', 'após', 'antes', 'durante', 'segundo', 'conforme', 'segundo', 'mediante', 'salvo', 'exceto', 'menos', 'além', 'aquém', 'ante', 'após', 'até', 'com', 'contra', 'de', 'desde', 'em', 'entre', 'para', 'perante', 'por', 'sem', 'sob', 'sobre', 'trás', 'ocupante', 'cargo', 'processo', 'consta', 'nomeou', 'atribui', 'constitui', 'estadual'] for palavra in palavras_nome)):
                
                # Verificar se já não foi encontrado (por CPF ou nome)
                if not any(n['cpf'] == cpf or n['nome'] == nome for n in nomeacoes):
                    nomeacoes.append({
                        'nome': nome,
                        'cpf': cpf,
                        'cargo': 'Cargo não especificado',
                        'contexto': match.group(0)[:300],
                        'padrao': padrao
                    })
    
    return nomeacoes

def extrair_detalhes_nomeacao(texto: str, nomeacao: dict) -> dict:
    """
    Extrai detalhes adicionais da nomeação.
    """
    nome = nomeacao['nome']
    cargo = nomeacao['cargo']
    
    # Buscar CPF
    cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
    cpf_match = re.search(cpf_pattern, nomeacao['contexto'])
    cpf = cpf_match.group(1) if cpf_match else "CPF não encontrado"
    
    # Buscar unidade/departamento
    unidade_patterns = [
        r'(?:da\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:de\s+)?[A-Z][a-z]+)',
        r'(?:Departamento\s+de\s+)([A-Z][a-z]+)',
        r'(?:Coordenação\s+de\s+)([A-Z][a-z]+)',
    ]
    
    unidade = "Unidade não especificada"
    for pattern in unidade_patterns:
        match = re.search(pattern, nomeacao['contexto'], re.IGNORECASE)
        if match:
            unidade = match.group(1)
            break
    
    # Buscar agência/secretaria
    agencia_patterns = [
        r'(?:Secretaria\s+de\s+)([A-Z][a-z]+)',
        r'(?:Ministério\s+da\s+)([A-Z][a-z]+)',
        r'(?:Governo\s+do\s+Estado\s+de\s+)([A-Z][a-z]+)',
    ]
    
    agencia = "Agência não especificada"
    for pattern in agencia_patterns:
        match = re.search(pattern, nomeacao['contexto'], re.IGNORECASE)
        if match:
            agencia = match.group(1)
            break
    
    return {
        'nome': nome,
        'cpf': cpf,
        'cargo': cargo,
        'unidade': unidade,
        'agencia': agencia,
        'contexto': nomeacao['contexto']
    }

def save_execution_data(pdf_url: str, nomeacoes: list, pdf_path: str):
    """
    Salva dados da execução para histórico.
    """
    try:
        hoje = datetime.now()
        data_execucao = hoje.strftime('%Y-%m-%d %H:%M:%S')
        
        dados = {
            'data_execucao': data_execucao,
            'pdf_url': pdf_url,
            'pdf_path': pdf_path,
            'nomeacoes_encontradas': len(nomeacoes),
            'nomeacoes': nomeacoes
        }
        
        # Salvar em JSON
        filename = f"execucao_{hoje.strftime('%Y%m%d_%H%M%S')}.json"
        json_path = DATA_DIR / filename
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        
        logging.info(f"Dados de execução salvos: {json_path}")
        
    except Exception as e:
        logging.error(f"Erro ao salvar dados de execução: {e}")

def criar_notificacao_notepad(nomeacoes: list, pdf_url: str, pdf_path: str):
    """
    Cria notificação em arquivo de texto e abre no notepad.
    """
    try:
        hoje = datetime.now()
        timestamp = hoje.strftime('%Y-%m-%d %H:%M:%S')
        
        # Criar pasta de notificações
        notificacao_dir = Path("notificacoes")
        notificacao_dir.mkdir(exist_ok=True)
        
        # Nome do arquivo
        notificacao_path = notificacao_dir / f"nomeacoes_uncisal_{hoje.strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(notificacao_path, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("NOMEAÇÕES UNCISAL - DOE/AL\n")
            f.write("=" * 60 + "\n")
            f.write(f"Data/Hora: {timestamp}\n")
            f.write(f"PDF: {pdf_url}\n")
            f.write(f"Arquivo: {pdf_path}\n")
            f.write("=" * 60 + "\n\n")
            
            if nomeacoes:
                f.write(f"TOTAL DE NOMEAÇÕES ENCONTRADAS: {len(nomeacoes)}\n\n")
                
                for i, nomeacao in enumerate(nomeacoes, 1):
                    f.write(f"NOMEAÇÃO {i}:\n")
                    f.write(f"  Nome: {nomeacao['nome']}\n")
                    f.write(f"  CPF: {nomeacao['cpf']}\n")
                    f.write(f"  Cargo: {nomeacao['cargo']}\n")
                    f.write(f"  Contexto: {nomeacao['contexto']}\n")
                    f.write("-" * 40 + "\n\n")
            else:
                f.write("NENHUMA NOMEAÇÃO ENCONTRADA\n\n")
            
            f.write("=" * 60 + "\n")
            f.write("FIM DO RELATÓRIO\n")
            f.write("=" * 60 + "\n")
        
        # Abrir no notepad automaticamente
        if ABRIR_NOTEPAD_AUTOMATICAMENTE:
            try:
                subprocess.run(['notepad.exe', str(notificacao_path)], check=True)
                logging.info(f"Notificação aberta no notepad: {notificacao_path}")
            except Exception as e:
                logging.error(f"Erro ao abrir notepad: {e}")
        
        return str(notificacao_path)
        
    except Exception as e:
        logging.error(f"Erro ao criar notificação: {e}")
        return None

def main():
    """
    Função principal do monitoramento.
    """
    try:
        logging.info("Iniciando monitoramento DOE/AL...")
        
        # Obter URL mais recente
        pdf_url = get_latest_doeal_url()
        logging.info(f"URL selecionada: {pdf_url}")
        
        # Baixar PDF
        pdf_path = download_pdf_with_retry(pdf_url)
        
        # Extrair texto
        texto = extract_text_from_pdf(pdf_path)
        if not texto:
            logging.error("Não foi possível extrair texto do PDF")
            return
        
        # Buscar nomeações
        nomeacoes_brutas = extract_nomeacoes_avancado(texto)
        logging.info(f"Nomeações brutas encontradas: {len(nomeacoes_brutas)}")
        
        # Extrair detalhes
        nomeacoes_detalhadas = []
        for nomeacao in nomeacoes_brutas:
            detalhes = extrair_detalhes_nomeacao(texto, nomeacao)
            nomeacoes_detalhadas.append(detalhes)
        
        # Salvar dados de execução
        save_execution_data(pdf_url, nomeacoes_detalhadas, pdf_path)
        
        # Criar notificação
        notificacao_path = criar_notificacao_notepad(nomeacoes_detalhadas, pdf_url, pdf_path)
        
        # Salvar resultado em arquivo separado
        resultado_path = "nomeacoes_resultado.txt"
        hoje = datetime.now()  # Definir a variável hoje
        with open(resultado_path, 'w', encoding='utf-8') as f:
            f.write(f"Monitoramento DOE/AL - {hoje.strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"PDF: {pdf_url}\n")
            f.write(f"Nomeações encontradas: {len(nomeacoes_detalhadas)}\n\n")
            
            if nomeacoes_detalhadas:
                for i, nomeacao in enumerate(nomeacoes_detalhadas, 1):
                    f.write(f"{i}. {nomeacao['nome']} - {nomeacao['cargo']}\n")
                    f.write(f"   CPF: {nomeacao['cpf']}\n")
                    f.write(f"   Unidade: {nomeacao['unidade']}\n")
                    f.write(f"   Agência: {nomeacao['agencia']}\n\n")
            else:
                f.write("Nenhuma nomeação da UNCISAL encontrada.\n")
        
        logging.info(f"Monitoramento concluído! Notificação salva em: {notificacao_path}")
        
    except Exception as e:
        logging.error(f"Erro no monitoramento: {e}")
        raise

if __name__ == '__main__':
    main() 