import requests
import pdfplumber
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Baixar PDF 50890
url = "https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890"
response = requests.get(url, timeout=30, verify=False)

if response.status_code == 200:
    with open("teste_50890.pdf", "wb") as f:
        f.write(response.content)
    print("PDF baixado!")
    
    # Extrair texto
    with pdfplumber.open("teste_50890.pdf") as pdf:
        texto = ""
        for i, pagina in enumerate(pdf.pages[:5], 1):  # Primeiras 5 páginas
            texto += pagina.extract_text() or ""
            print(f"Página {i} processada")
    
    # Salvar texto
    with open("texto_teste_50890.txt", "w", encoding="utf-8") as f:
        f.write(texto)
    
    print(f"Texto salvo! Tamanho: {len(texto)} caracteres")
    print("Primeiros 500 caracteres:")
    print(texto[:500])
    
    # Buscar UNCISAL
    if "UNCISAL" in texto:
        print("UNCISAL encontrado!")
    else:
        print("UNCISAL NÃO encontrado!")
        
    # Buscar RESOLVE nomear
    if "RESOLVE nomear" in texto:
        print("RESOLVE nomear encontrado!")
    else:
        print("RESOLVE nomear NÃO encontrado!")
        
else:
    print(f"Erro: {response.status_code}") 