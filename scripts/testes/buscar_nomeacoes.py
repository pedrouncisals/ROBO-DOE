import requests
import pdfplumber
import re
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def testar_id(id_teste):
    url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
    try:
        response = requests.head(url, timeout=5, verify=False)
        return response.status_code == 200
    except:
        return False

def extrair_texto_rapido(url):
    try:
        response = requests.get(url, timeout=15, verify=False)
        if response.status_code == 200:
            # Salvar PDF temporariamente
            with open("temp.pdf", "wb") as f:
                f.write(response.content)
            
            # Extrair texto
            with pdfplumber.open("temp.pdf") as pdf:
                texto = ""
                for pagina in pdf.pages[:3]:  # Primeiras 3 páginas
                    texto += pagina.extract_text() or ""
            
            # Remover arquivo temporário
            import os
            if os.path.exists("temp.pdf"):
                os.remove("temp.pdf")
                
            return texto
    except Exception as e:
        print(f"    Erro: {e}")
        return ""

def buscar_nomeacoes(texto):
    padroes = [
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+)?),\s+CPF\s+nº\s+(\d{3}\.\d{3}\.\d{3}-\d{2})',
    ]
    
    nomeacoes = []
    for padrao in padroes:
        matches = re.finditer(padrao, texto, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            nome = match.group(1).strip()
            cpf = match.group(2).strip()
            nomeacoes.append(f"Nome: {nome}, CPF: {cpf}")
    
    return nomeacoes

def main():
    print("Buscando nomeações em IDs do DOE/AL...")
    
    # Testar IDs de 50885 a 50895
    for id_teste in range(50885, 50896):
        print(f"\nTestando ID {id_teste}...")
        
        if testar_id(id_teste):
            print(f"ID {id_teste} existe!")
            url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
            texto = extrair_texto_rapido(url)
            
            if texto:
                # Buscar palavras-chave
                if "UNCISAL" in texto:
                    print(f"  ✅ UNCISAL encontrado no ID {id_teste}")
                
                if "RESOLVE nomear" in texto:
                    print(f"  ✅ RESOLVE nomear encontrado no ID {id_teste}")
                
                if "nomear" in texto:
                    print(f"  ✅ nomear encontrado no ID {id_teste}")
                
                # Buscar nomeações específicas
                nomeacoes = buscar_nomeacoes(texto)
                if nomeacoes:
                    print(f"  🎯 NOMEAÇÕES ENCONTRADAS no ID {id_teste}:")
                    for nomeacao in nomeacoes:
                        print(f"    {nomeacao}")
                else:
                    print(f"  ❌ Nenhuma nomeação encontrada no ID {id_teste}")
            else:
                print(f"  ❌ Erro ao extrair texto do ID {id_teste}")
        else:
            print(f"ID {id_teste} não existe")

if __name__ == "__main__":
    main() 