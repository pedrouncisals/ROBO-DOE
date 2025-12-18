# -*- coding: utf-8 -*-
"""
Script para descobrir e atualizar URLs do DOE/AL automaticamente.
Este script verifica diferentes padrões de URL e testa qual está funcionando.
Agora atualizado para trabalhar com IDs sequenciais: 50890, 50891, 50892...
"""

import requests
import re
import json
from datetime import datetime, timedelta
from pathlib import Path
import urllib3

# Desabilita avisos de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def testar_url(url: str) -> bool:
    """
    Testa se uma URL está acessível.
    """
    try:
        response = requests.head(url, timeout=10, verify=False)
        return response.status_code == 200
    except:
        return False

def descobrir_id_mais_recente():
    """
    Descobre o ID mais recente do DOE/AL testando sequencialmente.
    """
    print("🔍 Descobrindo ID mais recente do DOE/AL...")
    
    # ID base conhecido: 50890
    id_base = 50890
    id_mais_recente = None
    
    # Testa IDs em ordem decrescente (mais recente primeiro)
    for offset in range(50):  # Testa até 50 IDs para trás
        id_teste = id_base + offset
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        print(f"Testando ID {id_teste}...", end=" ")
        
        if testar_url(url):
            print("✅ FUNCIONAL")
            id_mais_recente = id_teste
            break
        else:
            print("❌")
    
    if id_mais_recente:
        print(f"\n✅ ID mais recente encontrado: {id_mais_recente}")
        return id_mais_recente
    else:
        print("\n❌ Nenhum ID funcional encontrado")
        return None

def testar_faixa_ids():
    """
    Testa uma faixa de IDs para encontrar todos os funcionais.
    """
    print("\n🔍 Testando faixa de IDs...")
    
    # Testa IDs de 50880 a 50900 (faixa ampla)
    ids_funcionais = []
    
    for id_num in range(50880, 50901):
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_num}'
        
        if testar_url(url):
            print(f"✅ ID {id_num} funcional")
            ids_funcionais.append(id_num)
        else:
            print(f"❌ ID {id_num} não funcional")
    
    return ids_funcionais

def descobrir_urls_doeal():
    """
    Descobre URLs funcionais do DOE/AL.
    """
    urls_funcionais = []
    
    # Padrões de URL conhecidos
    padroes_url = [
        # URL atual (funcionando)
        'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890',
        
        # URLs base para testar
        'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/',
        'https://www.imprensaoficialal.com.br/wp-content/uploads/diario_oficial/',
        'https://www.imprensaoficialal.com.br/diario-oficial/',
        
        # URLs alternativas
        'https://www.alagoas.al.gov.br/diario-oficial/',
        'https://www.alagoas.al.gov.br/imprensa-oficial/',
    ]
    
    print("🔍 Testando URLs do DOE/AL...")
    
    for url in padroes_url:
        if testar_url(url):
            print(f"✅ URL funcional: {url}")
            urls_funcionais.append(url)
        else:
            print(f"❌ URL não funcional: {url}")
    
    return urls_funcionais

def testar_ids_recentes():
    """
    Testa IDs recentes para encontrar o diário mais atual.
    """
    print("\n🔍 Testando IDs recentes...")
    
    # Testa IDs próximos ao atual (50890)
    ids_para_testar = range(50880, 50900)
    urls_funcionais = []
    
    for id_num in ids_para_testar:
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_num}'
        if testar_url(url):
            print(f"✅ ID {id_num} funcional: {url}")
            urls_funcionais.append(url)
        else:
            print(f"❌ ID {id_num} não funcional")
    
    return urls_funcionais

def testar_datas_recentes():
    """
    Testa URLs com datas recentes.
    """
    print("\n🔍 Testando URLs com datas recentes...")
    
    hoje = datetime.now()
    urls_funcionais = []
    
    # Testa últimos 7 dias
    for i in range(7):
        data = hoje - timedelta(days=i)
        data_str = data.strftime('%d-%m-%Y')
        
        urls_para_testar = [
            f'https://www.imprensaoficialal.com.br/wp-content/uploads/diario_oficial/{data_str}.pdf',
            f'https://www.imprensaoficialal.com.br/diario-oficial/{data_str}.pdf',
            f'https://www.alagoas.al.gov.br/diario-oficial/{data_str}.pdf',
        ]
        
        for url in urls_para_testar:
            if testar_url(url):
                print(f"✅ URL com data {data_str} funcional: {url}")
                urls_funcionais.append(url)
    
    return urls_funcionais

def salvar_urls_encontradas(urls: list, id_mais_recente: int = None):
    """
    Salva as URLs encontradas em arquivo JSON.
    """
    data = {
        'data_descoberta': datetime.now().isoformat(),
        'urls_funcionais': urls,
        'total_urls': len(urls),
        'id_mais_recente': id_mais_recente,
        'padrao_url': 'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id}'
    }
    
    with open('urls_doeal_encontradas.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ URLs salvas em urls_doeal_encontradas.json")

def atualizar_script_principal(urls: list, id_mais_recente: int = None):
    """
    Atualiza o script principal com as URLs encontradas.
    """
    if not urls:
        print("❌ Nenhuma URL encontrada para atualizar")
        return
    
    # Lê o script atual
    try:
        with open('monitor_doeal_automatico.py', 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Cria nova lista de URLs
        urls_str = ',\n    '.join([f"'{url}'" for url in urls])
        
        # Substitui a seção de URLs
        padrao_antigo = r'DOEAL_URLS = \[.*?\]'
        nova_secao = f'DOEAL_URLS = [\n    {urls_str}\n]'
        
        novo_conteudo = re.sub(padrao_antigo, nova_secao, conteudo, flags=re.DOTALL)
        
        # Adiciona informação sobre ID mais recente
        if id_mais_recente:
            # Adiciona comentário sobre o ID mais recente
            comentario_id = f"\n# ID mais recente conhecido: {id_mais_recente}"
            novo_conteudo = novo_conteudo.replace('# URLs atualizadas do DOE/AL', f'# URLs atualizadas do DOE/AL{comentario_id}')
        
        # Salva o script atualizado
        with open('monitor_doeal_automatico.py', 'w', encoding='utf-8') as f:
            f.write(novo_conteudo)
        
        print("✅ Script monitor_doeal_automatico.py atualizado com as novas URLs!")
        
    except Exception as e:
        print(f"❌ Erro ao atualizar script: {e}")

def criar_script_descoberta_automatica():
    """
    Cria um script para descobrir automaticamente o próximo ID.
    """
    script_content = '''# -*- coding: utf-8 -*-
"""
Script para descobrir automaticamente o próximo ID do DOE/AL.
Executa diariamente para encontrar novos diários.
"""

import requests
import urllib3
from datetime import datetime
import json

# Desabilita avisos de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def testar_url(url: str) -> bool:
    """Testa se uma URL está acessível."""
    try:
        response = requests.head(url, timeout=10, verify=False)
        return response.status_code == 200
    except:
        return False

def descobrir_proximo_id():
    """Descobre o próximo ID disponível do DOE/AL."""
    # ID base conhecido
    id_base = 50890
    
    # Testa IDs em ordem crescente
    for offset in range(20):  # Testa até 20 IDs para frente
        id_teste = id_base + offset
        url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
        
        if testar_url(url):
            return id_teste
    
    return None

def main():
    """Função principal."""
    print("🔍 Descobrindo próximo ID do DOE/AL...")
    
    proximo_id = descobrir_proximo_id()
    
    if proximo_id:
        print(f"✅ Próximo ID encontrado: {proximo_id}")
        
        # Salva o ID encontrado
        data = {
            'data_descoberta': datetime.now().isoformat(),
            'proximo_id': proximo_id,
            'url': f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{proximo_id}'
        }
        
        with open('proximo_id_doeal.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ ID salvo em proximo_id_doeal.json")
    else:
        print("❌ Nenhum ID novo encontrado")

if __name__ == '__main__':
    main()
'''
    
    with open('descobrir_proximo_id.py', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("✅ Script descobrir_proximo_id.py criado!")

def main():
    """
    Função principal.
    """
    print("🔧 ATUALIZADOR DE URLs DO DOE/AL")
    print("=" * 50)
    
    # Descobre ID mais recente
    id_mais_recente = descobrir_id_mais_recente()
    
    # Descobre URLs funcionais
    urls_funcionais = []
    
    # Testa URLs conhecidas
    urls_funcionais.extend(descobrir_urls_doeal())
    
    # Testa IDs recentes
    urls_funcionais.extend(testar_ids_recentes())
    
    # Testa datas recentes
    urls_funcionais.extend(testar_datas_recentes())
    
    # Remove duplicatas
    urls_funcionais = list(set(urls_funcionais))
    
    print(f"\n📊 RESULTADO:")
    print(f"Total de URLs funcionais encontradas: {len(urls_funcionais)}")
    print(f"ID mais recente: {id_mais_recente}")
    
    if urls_funcionais:
        print("\n✅ URLs funcionais:")
        for i, url in enumerate(urls_funcionais, 1):
            print(f"{i}. {url}")
        
        # Salva URLs encontradas
        salvar_urls_encontradas(urls_funcionais, id_mais_recente)
        
        # Atualiza script principal
        atualizar_script_principal(urls_funcionais, id_mais_recente)
        
        # Cria script de descoberta automática
        criar_script_descoberta_automatica()
        
        print(f"\n✅ Atualização concluída!")
        print(f"📋 URLs funcionais: {len(urls_funcionais)}")
        print(f"🔢 ID mais recente: {id_mais_recente}")
        print(f"📄 Script de descoberta automática criado")
    else:
        print("\n❌ Nenhuma URL funcional encontrada. Verifique a conectividade com a internet.")

if __name__ == '__main__':
    main() 