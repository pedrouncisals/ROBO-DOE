# -*- coding: utf-8 -*-
"""
Script para testar múltiplos PDFs e encontrar nomeações
"""

import requests
import pdfplumber
import re
from pathlib import Path

def testar_pdf_nomeacoes():
    """Testar múltiplos PDFs para encontrar nomeações"""
    
    # IDs para testar
    ids_teste = [50885, 50887, 50889, 50890, 50891, 50892, 50893, 50894, 50895]
    
    for id_teste in ids_teste:
        print(f"\n{'='*60}")
        print(f"TESTANDO ID: {id_teste}")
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
            
            # Salvar temporariamente
            temp_pdf = f"temp_{id_teste}.pdf"
            with open(temp_pdf, 'wb') as f:
                f.write(response.content)
            
            # Extrair texto
            try:
                with pdfplumber.open(temp_pdf) as pdf:
                    texto_completo = ""
                    for pagina in pdf.pages:
                        texto_pagina = pagina.extract_text()
                        if texto_pagina:
                            texto_completo += texto_pagina + "\n"
                    
                    print(f"📄 PDF processado: {len(texto_completo)} caracteres")
                    
                    # Buscar por palavras-chave
                    palavras_chave = ['RESOLVE', 'nomear', 'UNCISAL', 'CPF']
                    encontrou_chave = False
                    
                    for palavra in palavras_chave:
                        count = texto_completo.upper().count(palavra.upper())
                        if count > 0:
                            print(f"🔍 '{palavra}': {count} ocorrências")
                            encontrou_chave = True
                    
                    if not encontrou_chave:
                        print("❌ Nenhuma palavra-chave encontrada")
                        continue
                    
                    # Buscar por padrões de nomeação
                    padroes = [
                        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                    ]
                    
                    nomeacoes_encontradas = []
                    
                    for i, padrao in enumerate(padroes):
                        matches = re.findall(padrao, texto_completo, re.IGNORECASE)
                        if matches:
                            print(f"📋 Padrão {i+1} encontrou {len(matches)} matches")
                            for match in matches:
                                if isinstance(match, tuple):
                                    nome = match[0] if match[0] else "Nome não encontrado"
                                    cpf = match[1] if len(match) > 1 and match[1] else "CPF não encontrado"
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
                    
            except Exception as e:
                print(f"❌ Erro ao processar PDF: {e}")
            
            # Limpar arquivo temporário
            try:
                Path(temp_pdf).unlink()
            except:
                pass
                
        except Exception as e:
            print(f"❌ Erro ao testar ID {id_teste}: {e}")

if __name__ == '__main__':
    testar_pdf_nomeacoes() 