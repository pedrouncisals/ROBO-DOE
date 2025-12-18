# -*- coding: utf-8 -*-
"""
Script para encontrar o ID correto do dia 23/07 com nomeações
"""

import requests
import pdfplumber
import re
from pathlib import Path

def encontrar_id_23():
    """Encontrar o ID que contém nomeações do dia 23/07"""
    
    print("🔍 PROCURANDO ID DO DIA 23/07 COM NOMEAÇÕES...")
    
    # Testar uma faixa maior de IDs
    ids_teste = list(range(50880, 50900))  # 20 IDs
    
    for id_teste in ids_teste:
        print(f"\n--- Testando ID {id_teste} ---")
        
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        try:
            # Verificar se existe
            response = requests.head(url, timeout=5, verify=False)
            if response.status_code != 200:
                continue
            
            # Baixar PDF
            response = requests.get(url, timeout=15, verify=False)
            if response.status_code != 200:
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
                    
                    # Buscar por data 23/07
                    if "23" in texto_completo and "Julho" in texto_completo:
                        print(f"🎯 ENCONTROU DATA 23/07 no ID {id_teste}!")
                        
                        # Buscar por nomeações
                        padroes_nomeacao = [
                            r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                            r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?)',
                            r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
                        ]
                        
                        nomeacoes_encontradas = []
                        
                        for padrao in padroes_nomeacao:
                            matches = re.findall(padrao, texto_completo, re.IGNORECASE)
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
                            print(f"🎉 ENCONTROU {len(nomeacoes_encontradas)} NOMEAÇÕES no ID {id_teste}!")
                            for nomeacao in nomeacoes_encontradas:
                                print(f"  📝 {nomeacao['nome']} - CPF: {nomeacao['cpf']}")
                            
                            # Salvar o PDF correto
                            pdf_correto = f"pdfs_doeal/DOEAL_23-07-2025.pdf"
                            Path("pdfs_doeal").mkdir(exist_ok=True)
                            with open(pdf_correto, 'wb') as f:
                                f.write(response.content)
                            print(f"💾 PDF salvo como: {pdf_correto}")
                            
                            return id_teste
                        else:
                            print(f"❌ ID {id_teste} tem data 23/07 mas não encontrou nomeações válidas")
                    
            except Exception as e:
                print(f"❌ Erro ao processar PDF {id_teste}: {e}")
            
            # Limpar arquivo temporário
            try:
                Path(temp_pdf).unlink()
            except:
                pass
                
        except Exception as e:
            continue
    
    print("❌ Nenhum ID encontrado com nomeações do dia 23/07")
    return None

if __name__ == '__main__':
    id_encontrado = encontrar_id_23()
    if id_encontrado:
        print(f"\n✅ ID CORRETO ENCONTRADO: {id_encontrado}")
        print(f"Agora podemos atualizar o sistema para usar este ID!")
    else:
        print(f"\n❌ Nenhum ID encontrado. Vamos testar uma faixa maior...") 