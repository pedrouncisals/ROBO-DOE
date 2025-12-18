# -*- coding: utf-8 -*-
"""
Script para testar os IDs 50878 e 50879 do dia 23/07
"""

import requests
import pdfplumber
import re
from pathlib import Path

def testar_ids_23():
    """Testar os IDs específicos do dia 23/07"""
    
    ids_23 = [50878, 50879]
    
    for id_teste in ids_23:
        print(f"\n{'='*60}")
        print(f"TESTANDO ID {id_teste} - DIA 23/07")
        print(f"{'='*60}")
        
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        try:
            # Verificar se existe
            response = requests.head(url, timeout=5, verify=False)
            if response.status_code != 200:
                print(f"❌ ID {id_teste} não existe")
                continue
            
            print(f"✅ ID {id_teste} existe")
            
            # Baixar PDF
            response = requests.get(url, timeout=15, verify=False)
            if response.status_code != 200:
                print(f"❌ Erro ao baixar PDF {id_teste}")
                continue
            
            # Salvar PDF
            pdf_path = f"pdfs_doeal/DOEAL_{id_teste}.pdf"
            Path("pdfs_doeal").mkdir(exist_ok=True)
            with open(pdf_path, 'wb') as f:
                f.write(response.content)
            
            print(f"💾 PDF salvo: {pdf_path}")
            
            # Extrair texto
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    texto_completo = ""
                    for i, pagina in enumerate(pdf.pages, 1):
                        texto_pagina = pagina.extract_text()
                        if texto_pagina:
                            texto_completo += texto_pagina + "\n"
                        print(f"📄 Página {i}/{len(pdf.pages)} processada")
                    
                    print(f"📄 PDF processado: {len(texto_completo)} caracteres")
                    
                    # Buscar por palavras-chave
                    palavras_chave = ['RESOLVE', 'nomear', 'UNCISAL', 'CPF', '23', 'Julho']
                    for palavra in palavras_chave:
                        count = texto_completo.upper().count(palavra.upper())
                        if count > 0:
                            print(f"🔍 '{palavra}': {count} ocorrências")
                    
                    # Buscar por padrões de nomeação
                    padroes = [
                        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                        r'CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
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
                                    not any(palavra.lower() in ['que', 'para', 'com', 'dos', 'das', 'de', 'da', 'do', 'e', 'o', 'a', 'em', 'no', 'na', 'por', 'sem', 'sob', 'sobre', 'entre', 'contra', 'desde', 'até', 'após', 'antes', 'durante', 'segundo', 'conforme', 'segundo', 'mediante', 'salvo', 'exceto', 'menos', 'além', 'aquém', 'ante', 'após', 'até', 'com', 'contra', 'de', 'desde', 'em', 'entre', 'para', 'perante', 'por', 'sem', 'sob', 'sobre', 'trás', 'ocupante', 'cargo', 'processo', 'consta', 'nomeou'] for palavra in palavras_nome)):
                                    
                                    nomeacoes_encontradas.append({
                                        'nome': nome.strip(),
                                        'cpf': cpf.strip(),
                                        'id_pdf': id_teste
                                    })
                    
                    if nomeacoes_encontradas:
                        print(f"🎉 ENCONTROU {len(nomeacoes_encontradas)} NOMEAÇÕES VÁLIDAS!")
                        for nomeacao in nomeacoes_encontradas:
                            print(f"  📝 {nomeacao['nome']} - CPF: {nomeacao['cpf']}")
                    else:
                        print("❌ Nenhuma nomeação válida encontrada")
                    
                    # Buscar por contexto UNCISAL
                    if "UNCISAL" in texto_completo:
                        print(f"🔍 ENCONTROU 'UNCISAL' no ID {id_teste}!")
                        # Encontrar contexto das menções à UNCISAL
                        contextos_uncisal = re.findall(r'([^.]*UNCISAL[^.]*)', texto_completo, re.IGNORECASE)
                        for contexto in contextos_uncisal[:3]:  # Primeiros 3 contextos
                            print(f"  📄 Contexto UNCISAL: {contexto[:200]}...")
                    
            except Exception as e:
                print(f"❌ Erro ao processar PDF: {e}")
                
        except Exception as e:
            print(f"❌ Erro ao testar ID {id_teste}: {e}")

if __name__ == '__main__':
    testar_ids_23() 