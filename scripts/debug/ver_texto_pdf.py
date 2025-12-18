# -*- coding: utf-8 -*-
"""
Script para ver o texto exato do PDF
"""

import pdfplumber
import re
from pathlib import Path

def ver_texto_pdf():
    """Ver o texto exato do PDF"""
    
    pdf_path = "pdfs_doeal/DOEAL_50892.pdf"
    
    if not Path(pdf_path).exists():
        print(f"PDF não encontrado: {pdf_path}")
        return
    
    print(f"=== ANALISANDO PDF: {pdf_path} ===")
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            
            for i, pagina in enumerate(pdf.pages, 1):
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
                    print(f"\n--- PÁGINA {i} ---")
                    print(texto_pagina[:1000])  # Primeiros 1000 chars
                    
                    # Buscar por palavras-chave
                    if "RESOLVE" in texto_pagina:
                        print("🔍 ENCONTROU 'RESOLVE'!")
                        
                    if "nomear" in texto_pagina:
                        print("🔍 ENCONTROU 'nomear'!")
                        
                    if "UNCISAL" in texto_pagina:
                        print("🔍 ENCONTROU 'UNCISAL'!")
                        
                    if "CPF" in texto_pagina:
                        print("🔍 ENCONTROU 'CPF'!")
                        
                    # Buscar por padrões de nomeação
                    padroes_nomeacao = [
                        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+)',
                        r'nomear\s+([A-Z][A-Z\s]+)',
                        r'([A-Z][A-Z\s]+),\s+CPF',
                    ]
                    
                    for j, padrao in enumerate(padroes_nomeacao):
                        matches = re.findall(padrao, texto_pagina, re.IGNORECASE)
                        if matches:
                            print(f"📋 Padrão {j+1} encontrou: {matches[:3]}")
                
                if i >= 5:  # Limitar a 5 páginas
                    break
            
            print(f"\n=== RESUMO ===")
            print(f"Total de páginas: {len(pdf.pages)}")
            print(f"Texto total: {len(texto_completo)} caracteres")
            
            # Buscar por CPFs no texto completo
            cpfs = re.findall(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto_completo)
            print(f"CPFs encontrados: {len(cpfs)}")
            print(f"CPFs: {cpfs[:5]}")  # Primeiros 5
            
            # Buscar por "RESOLVE nomear" no texto completo
            resolve_nomear = re.findall(r'RESOLVE\s+nomear\s+([^,]+)', texto_completo, re.IGNORECASE)
            print(f"RESOLVE nomear encontrados: {len(resolve_nomear)}")
            print(f"Exemplos: {resolve_nomear[:3]}")
            
    except Exception as e:
        print(f"Erro ao processar PDF: {e}")

if __name__ == '__main__':
    ver_texto_pdf() 