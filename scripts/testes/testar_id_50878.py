# -*- coding: utf-8 -*-
"""
Testar ID 50878 com padrões atualizados
"""

import requests
import pdfplumber
import re
from pathlib import Path

def testar_id_50878():
    """Testar ID 50878 com padrões atualizados"""
    
    print("🔍 TESTANDO ID 50878 COM PADRÕES ATUALIZADOS...")
    
    url = 'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50878'
    
    try:
        # Baixar PDF
        response = requests.get(url, timeout=15, verify=False)
        if response.status_code != 200:
            print(f"❌ Erro ao baixar PDF: {response.status_code}")
            return
        
        # Salvar PDF
        pdf_path = "pdfs_doeal/DOEAL_50878_test.pdf"
        Path("pdfs_doeal").mkdir(exist_ok=True)
        with open(pdf_path, 'wb') as f:
            f.write(response.content)
        
        print(f"💾 PDF salvo: {pdf_path}")
        
        # Extrair texto
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            for i, pagina in enumerate(pdf.pages, 1):
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
                print(f"📄 Página {i}/{len(pdf.pages)} processada")
            
            print(f"📄 PDF processado: {len(texto_completo)} caracteres")
            
            # Buscar por palavras-chave
            palavras_chave = ['RESOLVE', 'nomear', 'UNCISAL', 'CPF']
            for palavra in palavras_chave:
                count = texto_completo.upper().count(palavra.upper())
                print(f"🔍 '{palavra}': {count} ocorrências")
            
            # Padrões atualizados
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
            
            nomeacoes_encontradas = []
            
            for i, padrao in enumerate(padroes):
                matches = re.findall(padrao, texto_completo, re.IGNORECASE)
                if matches:
                    print(f"📋 Padrão {i+1} encontrou {len(matches)} matches")
                    for match in matches:
                        if isinstance(match, tuple):
                            if match[0].isdigit() or '.' in match[0]:
                                # Primeiro grupo é CPF
                                cpf = match[0]
                                nome = match[1] if len(match) > 1 else "Nome não encontrado"
                            else:
                                # Primeiro grupo é nome
                                nome = match[0]
                                cpf = match[1] if len(match) > 1 else "CPF não encontrado"
                        else:
                            nome = match
                            cpf = "CPF não encontrado"
                        
                        # Filtrar nomes válidos
                        palavras_nome = nome.split()
                        if (len(palavras_nome) >= 3 and 
                            all(len(palavra) > 2 for palavra in palavras_nome) and
                            not any(palavra.lower() in ['que', 'para', 'com', 'dos', 'das', 'de', 'da', 'do', 'e', 'o', 'a', 'em', 'no', 'na', 'por', 'sem', 'sob', 'sobre', 'entre', 'contra', 'desde', 'até', 'após', 'antes', 'durante', 'segundo', 'conforme', 'segundo', 'mediante', 'salvo', 'exceto', 'menos', 'além', 'aquém', 'ante', 'após', 'até', 'com', 'contra', 'de', 'desde', 'em', 'entre', 'para', 'perante', 'por', 'sem', 'sob', 'sobre', 'trás', 'ocupante', 'cargo', 'processo', 'consta', 'nomeou', 'atribui', 'constitui', 'estadual'] for palavra in palavras_nome)):
                            
                            nomeacoes_encontradas.append({
                                'nome': nome.strip(),
                                'cpf': cpf.strip(),
                                'id_pdf': 50878
                            })
            
            if nomeacoes_encontradas:
                print(f"🎉 ENCONTROU {len(nomeacoes_encontradas)} NOMEAÇÕES VÁLIDAS!")
                for nomeacao in nomeacoes_encontradas:
                    print(f"  📝 {nomeacao['nome']} - CPF: {nomeacao['cpf']}")
            else:
                print("❌ Nenhuma nomeação válida encontrada")
                
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == '__main__':
    testar_id_50878() 