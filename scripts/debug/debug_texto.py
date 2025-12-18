import requests
import pdfplumber
import re
from pathlib import Path
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def baixar_pdf(url, nome_arquivo):
    try:
        response = requests.get(url, timeout=15, verify=False)
        if response.status_code == 200:
            with open(nome_arquivo, 'wb') as f:
                f.write(response.content)
            return True
        return False
    except Exception as e:
        print(f"Erro ao baixar PDF: {e}")
        return False

def extrair_texto_pdf(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            for i, pagina in enumerate(pdf.pages, 1):
                try:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_completo += texto_pagina + "\n"
                except Exception as e:
                    print(f"Erro ao processar página {i}: {e}")
                    continue
            return texto_completo
    except Exception as e:
        print(f"Erro ao abrir PDF {pdf_path}: {e}")
        return ""

def buscar_palavras_chave(texto):
    """Busca palavras-chave relacionadas a nomeações UNCISAL"""
    palavras_chave = [
        'RESOLVE nomear',
        'UNCISAL',
        'nomear',
        'nomeado',
        'CPF nº',
        'Universidade Estadual de Ciências da Saúde'
    ]
    
    resultados = []
    for palavra in palavras_chave:
        if palavra.lower() in texto.lower():
            # Encontrar contexto ao redor da palavra
            index = texto.lower().find(palavra.lower())
            inicio = max(0, index - 100)
            fim = min(len(texto), index + len(palavra) + 200)
            contexto = texto[inicio:fim]
            resultados.append(f"Palavra: {palavra}")
            resultados.append(f"Contexto: {contexto}")
            resultados.append("-" * 50)
    
    return resultados

def main():
    # Testar o PDF 50890 (que pode ter as nomeações)
    url = "https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890"
    nome_arquivo = "debug_pdf_50890.pdf"
    
    print("Baixando PDF 50890...")
    if baixar_pdf(url, nome_arquivo):
        print("PDF baixado com sucesso!")
        
        print("Extraindo texto...")
        texto = extrair_texto_pdf(nome_arquivo)
        
        print(f"Tamanho do texto: {len(texto)} caracteres")
        print("Primeiros 1000 caracteres:")
        print(texto[:1000])
        print("\n" + "="*50)
        
        print("Buscando palavras-chave...")
        resultados = buscar_palavras_chave(texto)
        
        if resultados:
            print("PALAVRAS-CHAVE ENCONTRADAS:")
            for resultado in resultados:
                print(resultado)
        else:
            print("Nenhuma palavra-chave encontrada!")
            
        # Salvar texto completo para análise
        with open("texto_completo_50890.txt", "w", encoding="utf-8") as f:
            f.write(texto)
        print("\nTexto completo salvo em: texto_completo_50890.txt")
        
    else:
        print("Erro ao baixar PDF!")

if __name__ == "__main__":
    main() 