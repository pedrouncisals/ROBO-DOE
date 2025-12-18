# -*- coding: utf-8 -*-
"""
Script para testar e descobrir IDs funcionais do DOE/AL.
Este script testa uma faixa de IDs para encontrar quais estão funcionando.
"""

import requests
import json
from datetime import datetime
import urllib3

# Desabilita avisos de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def testar_id(id_num: int) -> bool:
    """
    Testa se um ID específico está funcionando.
    """
    url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_num}'
    try:
        response = requests.head(url, timeout=10, verify=False)
        return response.status_code == 200
    except:
        return False

def testar_faixa_ids(inicio: int, fim: int):
    """
    Testa uma faixa de IDs e retorna os funcionais.
    """
    print(f"🔍 Testando IDs de {inicio} a {fim}...")
    
    ids_funcionais = []
    
    for id_num in range(inicio, fim + 1):
        print(f"Testando ID {id_num}...", end=" ")
        
        if testar_id(id_num):
            print("✅ FUNCIONAL")
            ids_funcionais.append(id_num)
        else:
            print("❌")
    
    return ids_funcionais

def salvar_resultados(ids_funcionais: list):
    """
    Salva os resultados em arquivo JSON.
    """
    data = {
        'data_teste': datetime.now().isoformat(),
        'ids_funcionais': ids_funcionais,
        'total_funcionais': len(ids_funcionais),
        'faixa_testada': '50880-50900'
    }
    
    with open('ids_funcionais_doeal.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Resultados salvos em ids_funcionais_doeal.json")

def main():
    """
    Função principal.
    """
    print("🔧 TESTADOR DE IDs DO DOE/AL")
    print("=" * 50)
    
    # Testa faixa de IDs
    ids_funcionais = testar_faixa_ids(50880, 50900)
    
    print(f"\n📊 RESULTADO:")
    print(f"Total de IDs funcionais encontrados: {len(ids_funcionais)}")
    
    if ids_funcionais:
        print("\n✅ IDs funcionais:")
        for i, id_num in enumerate(ids_funcionais, 1):
            print(f"{i}. {id_num}")
        
        # Salva resultados
        salvar_resultados(ids_funcionais)
        
        print(f"\n✅ Teste concluído!")
        print(f"📋 IDs funcionais: {len(ids_funcionais)}")
        print(f"🔢 Maior ID: {max(ids_funcionais)}")
        print(f"🔢 Menor ID: {min(ids_funcionais)}")
    else:
        print("\n❌ Nenhum ID funcional encontrado.")

if __name__ == '__main__':
    main() 