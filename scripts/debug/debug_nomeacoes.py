# -*- coding: utf-8 -*-
"""
Script de debug para testar extração de nomeações
"""

import requests
import pdfplumber
import re
from pathlib import Path

def testar_padroes_regex():
    """Testa os padrões regex com exemplos reais"""
    
    # Exemplo real de nomeação
    texto_exemplo = """
    O GOVERNADOR DO ESTADO DE ALAGOAS, no uso das
    atribuições que lhe confere o inciso XIV do art. 107 da Constituição
    Estadual, RESOLVE nomear FERNANDA KAROLINE
    OLIVEIRA CALIXTO, CPF nº 050.625.544-11, para exercer
    o cargo, de provimento em comissão, de Assessor de Relações
    Internacionais, Nível ASUNC-2, da Universidade Estadual de
    Ciências da Saúde de Alagoas - UNCISAL, do Serviço Civil do
    Poder Executivo, vago em decorrência da exoneração de Marisa
    Siqueira Brandao Canuto.
    """
    
    print("=== TESTE DE PADRÕES REGEX ===")
    print(f"Texto de exemplo: {texto_exemplo[:200]}...")
    
    padroes = [
        # Padrão principal: RESOLVE nomear [NOME COMPLETO], CPF nº [CPF], para exercer o cargo de [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+para\s+exercer\s+o\s+cargo[^,]*?,\s+([^,]+?)(?:,\s+da\s+Universidade\s+Estadual\s+de\s+Ciências\s+da\s+Saúde\s+de\s+Alagoas\s+-\s+UNCISAL)?',
        
        # Padrão alternativo: RESOLVE nomear [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão: nomear [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+para\s+([^,]+?)(?:\s+da\s+UNCISAL)?',
        
        # Padrão: [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2}),\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão mais flexível: RESOLVE nomear [NOME COMPLETO] para [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4})\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão: [NOME COMPLETO] nomeado para [CARGO]
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4})\s+nomeado\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
    ]
    
    for i, padrao in enumerate(padroes, 1):
        print(f"\n--- Padrão {i} ---")
        print(f"Regex: {padrao}")
        
        matches = re.finditer(padrao, texto_exemplo, re.IGNORECASE | re.MULTILINE)
        encontrou = False
        
        for match in matches:
            encontrou = True
            nome = match.group(1).strip() if match.groups() else "Nome não encontrado"
            cpf = match.group(2).strip() if len(match.groups()) > 1 and match.group(2) else "CPF não encontrado"
            cargo = match.group(3).strip() if len(match.groups()) > 2 and match.group(3) else "Cargo não especificado"
            
            print(f"✅ ENCONTRADO:")
            print(f"  Nome: {nome}")
            print(f"  CPF: {cpf}")
            print(f"  Cargo: {cargo}")
            print(f"  Contexto: {match.group(0)[:100]}...")
            
            # Testar filtros
            palavras_nome = nome.split()
            print(f"  Palavras no nome: {len(palavras_nome)}")
            print(f"  Palavras > 2 chars: {all(len(palavra) > 2 for palavra in palavras_nome)}")
            
            palavras_proibidas = ['que', 'para', 'com', 'dos', 'das', 'de', 'da', 'do', 'e', 'o', 'a', 'em', 'no', 'na', 'por', 'sem', 'sob', 'sobre', 'entre', 'contra', 'desde', 'até', 'após', 'antes', 'durante', 'segundo', 'conforme', 'segundo', 'mediante', 'salvo', 'exceto', 'menos', 'além', 'aquém', 'ante', 'após', 'até', 'com', 'contra', 'de', 'desde', 'em', 'entre', 'para', 'perante', 'por', 'sem', 'sob', 'sobre', 'trás', 'ocupante', 'cargo', 'processo', 'consta', 'nomeou']
            
            tem_palavra_proibida = any(palavra.lower() in palavras_proibidas for palavra in palavras_nome)
            print(f"  Tem palavra proibida: {tem_palavra_proibida}")
            
            if tem_palavra_proibida:
                print(f"  ❌ REJEITADO: contém palavra proibida")
            elif len(palavras_nome) < 3:
                print(f"  ❌ REJEITADO: menos de 3 palavras")
            elif not all(len(palavra) > 2 for palavra in palavras_nome):
                print(f"  ❌ REJEITADO: palavra com 2 chars ou menos")
            else:
                print(f"  ✅ ACEITO: nome válido")
        
        if not encontrou:
            print("❌ Nenhum match encontrado")

def testar_pdf_real():
    """Testa com um PDF real"""
    print("\n=== TESTE COM PDF REAL ===")
    
    # Testar com um PDF que sabemos que tem nomeações
    pdf_path = "pdfs_doeal/DOEAL_50892.pdf"
    
    if Path(pdf_path).exists():
        print(f"Testando PDF: {pdf_path}")
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                texto_completo = ""
                for i, pagina in enumerate(pdf.pages, 1):
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_completo += texto_pagina + "\n"
                    if i > 10:  # Limitar a 10 páginas para teste
                        break
                
                print(f"Texto extraído (primeiros 500 chars): {texto_completo[:500]}...")
                
                # Buscar por padrões simples primeiro
                padroes_simples = [
                    r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                    r'CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                    r'UNCISAL',
                ]
                
                for i, padrao in enumerate(padroes_simples):
                    matches = re.findall(padrao, texto_completo, re.IGNORECASE)
                    print(f"Padrão {i+1} encontrou {len(matches)} matches: {matches[:3]}")
                
        except Exception as e:
            print(f"Erro ao processar PDF: {e}")
    else:
        print(f"PDF não encontrado: {pdf_path}")

if __name__ == '__main__':
    testar_padroes_regex()
    testar_pdf_real() 