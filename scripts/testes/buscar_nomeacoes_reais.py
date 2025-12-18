# -*- coding: utf-8 -*-
"""
Script para buscar nomeações reais no PDF
"""

import pdfplumber
import re
from pathlib import Path

def buscar_nomeacoes_reais():
    """Buscar nomeações reais no PDF"""
    
    pdf_path = "pdfs_doeal/DOEAL_50892.pdf"
    
    if not Path(pdf_path).exists():
        print(f"PDF não encontrado: {pdf_path}")
        return
    
    print(f"=== BUSCANDO NOMEAÇÕES REAIS ===")
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            
            for i, pagina in enumerate(pdf.pages, 1):
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
                
                if i > 20:  # Limitar a 20 páginas
                    break
            
            print(f"Texto analisado: {len(texto_completo)} caracteres")
            
            # Buscar por diferentes padrões de nomeação
            padroes = [
                # Padrão 1: RESOLVE + nome + CPF
                r'RESOLVE\s+([^,]+),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                
                # Padrão 2: nome + CPF + cargo
                r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+([^,]+)',
                
                # Padrão 3: nome + CPF
                r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                
                # Padrão 4: CPF + nome
                r'CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                
                # Padrão 5: nome + cargo + UNCISAL
                r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)\s+([^,]+?)\s+UNCISAL',
                
                # Padrão 6: RESOLVE + qualquer coisa + CPF
                r'RESOLVE\s+([^,]*?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                
                # Padrão 7: nome + para + cargo
                r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)\s+para\s+([^,]+)',
            ]
            
            for i, padrao in enumerate(padroes, 1):
                print(f"\n--- Padrão {i} ---")
                matches = re.finditer(padrao, texto_completo, re.IGNORECASE | re.MULTILINE)
                
                encontrou = False
                for match in matches:
                    encontrou = True
                    grupos = match.groups()
                    print(f"✅ ENCONTRADO:")
                    print(f"  Match completo: {match.group(0)[:100]}...")
                    print(f"  Grupos: {grupos}")
                    
                    # Tentar extrair nome, CPF e cargo
                    if len(grupos) >= 2:
                        if 'CPF' in match.group(0):
                            # Tem CPF
                            if grupos[0].isdigit() or '.' in grupos[0]:
                                # Primeiro grupo é CPF
                                cpf = grupos[0]
                                nome = grupos[1] if len(grupos) > 1 else "Nome não encontrado"
                                cargo = grupos[2] if len(grupos) > 2 else "Cargo não especificado"
                            else:
                                # Primeiro grupo é nome
                                nome = grupos[0]
                                cpf = grupos[1] if len(grupos) > 1 else "CPF não encontrado"
                                cargo = grupos[2] if len(grupos) > 2 else "Cargo não especificado"
                            
                            print(f"  Nome: {nome}")
                            print(f"  CPF: {cpf}")
                            print(f"  Cargo: {cargo}")
                        else:
                            # Não tem CPF
                            nome = grupos[0]
                            cargo = grupos[1] if len(grupos) > 1 else "Cargo não especificado"
                            print(f"  Nome: {nome}")
                            print(f"  Cargo: {cargo}")
                
                if not encontrou:
                    print("❌ Nenhum match encontrado")
            
            # Buscar por palavras-chave específicas
            print(f"\n=== PALAVRAS-CHAVE ===")
            palavras_chave = ['RESOLVE', 'nomear', 'nomeado', 'nomeação', 'UNCISAL', 'CPF', 'cargo']
            for palavra in palavras_chave:
                count = texto_completo.upper().count(palavra.upper())
                print(f"'{palavra}': {count} ocorrências")
            
            # Buscar por CPFs e contexto
            print(f"\n=== CPFs ENCONTRADOS ===")
            cpfs = re.findall(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto_completo)
            for cpf in cpfs:
                # Encontrar contexto do CPF
                contexto = re.search(rf'([^.]*{cpf}[^.]*)', texto_completo)
                if contexto:
                    print(f"CPF: {cpf}")
                    print(f"Contexto: {contexto.group(1)[:200]}...")
                    print("-" * 50)
            
    except Exception as e:
        print(f"Erro ao processar PDF: {e}")

if __name__ == '__main__':
    buscar_nomeacoes_reais() 