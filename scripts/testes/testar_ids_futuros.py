# -*- coding: utf-8 -*-
"""
Sistema Proativo de Descoberta de IDs Futuros - DOE/AL
Testa IDs sequenciais para encontrar novos diários antes de serem oficialmente anunciados.
"""

import requests
import json
import logging
from datetime import datetime
from pathlib import Path
import urllib3

# Desabilitar avisos SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configurações
LOGS_DIR = Path('logs')
DATA_DIR = Path('data')
RESULTADOS_DIR = Path('resultados')

# Criar diretórios
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
RESULTADOS_DIR.mkdir(exist_ok=True)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / 'testar_ids_futuros.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def testar_id_futuro(id_teste: int) -> dict:
    """
    Testa se um ID específico do DOE/AL existe.
    """
    url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id_teste}'
    
    try:
        response = requests.head(url, timeout=10, verify=False)
        existe = response.status_code == 200
        
        resultado = {
            'id': id_teste,
            'url': url,
            'existe': existe,
            'status_code': response.status_code,
            'timestamp': datetime.now().isoformat()
        }
        
        if existe:
            logging.info(f"ID {id_teste} ENCONTRADO: {url}")
        else:
            logging.debug(f"ID {id_teste} não existe (Status: {response.status_code})")
            
        return resultado
        
    except Exception as e:
        logging.warning(f"Erro ao testar ID {id_teste}: {e}")
        return {
            'id': id_teste,
            'url': url,
            'existe': False,
            'erro': str(e),
            'timestamp': datetime.now().isoformat()
        }

def testar_ids_futuros_proativo(id_base: int = 50892, range_teste: int = 10) -> list:
    """
    Testa IDs futuros de forma proativa.
    """
    logging.info(f"SISTEMA PROATIVO DE DESCOBERTA DE IDs FUTUROS")
    logging.info(f"ID base: {id_base}")
    logging.info(f"Range de teste: {range_teste} IDs")
    logging.info(f"Testando IDs de {id_base + 1} até {id_base + range_teste}")
    
    resultados = []
    ids_encontrados = []
    
    for offset in range(1, range_teste + 1):
        id_teste = id_base + offset
        resultado = testar_id_futuro(id_teste)
        resultados.append(resultado)
        
        if resultado['existe']:
            ids_encontrados.append(id_teste)
        
        # Pequena pausa para não sobrecarregar o servidor
        import time
        time.sleep(0.5)
    
    return resultados, ids_encontrados

def salvar_resultados_futuros(resultados: list, ids_encontrados: list):
    """
    Salva os resultados dos testes de IDs futuros.
    """
    hoje = datetime.now()
    
    # Dados para salvar
    dados = {
        'data_teste': hoje.isoformat(),
        'total_testados': len(resultados),
        'ids_encontrados': ids_encontrados,
        'maior_id_encontrado': max(ids_encontrados) if ids_encontrados else None,
        'resultados_detalhados': resultados
    }
    
    # Salvar em JSON
    filename = f"teste_ids_futuros_{hoje.strftime('%Y%m%d_%H%M%S')}.json"
    json_path = RESULTADOS_DIR / filename
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    
    logging.info(f"Resultados salvos em: {json_path}")
    
    # Salvar resumo em texto
    resumo_path = RESULTADOS_DIR / f"resumo_ids_futuros_{hoje.strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(resumo_path, 'w', encoding='utf-8') as f:
        f.write(f"TESTE DE IDs FUTUROS - DOE/AL\n")
        f.write(f"Data: {hoje.strftime('%d/%m/%Y %H:%M:%S')}\n")
        f.write(f"=" * 50 + "\n\n")
        
        f.write(f"Total de IDs testados: {len(resultados)}\n")
        f.write(f"IDs encontrados: {len(ids_encontrados)}\n")
        
        if ids_encontrados:
            f.write(f"Maior ID encontrado: {max(ids_encontrados)}\n")
            f.write(f"IDs encontrados: {', '.join(map(str, ids_encontrados))}\n")
        else:
            f.write("Nenhum novo ID encontrado.\n")
        
        f.write(f"\nDetalhes:\n")
        for resultado in resultados:
            status = "ENCONTRADO" if resultado['existe'] else "NÃO EXISTE"
            f.write(f"ID {resultado['id']}: {status}\n")
    
    logging.info(f"Resumo salvo em: {resumo_path}")
    
    return json_path, resumo_path

def atualizar_ultimo_id_conhecido(maior_id: int):
    """
    Atualiza o último ID conhecido no script principal.
    """
    try:
        # Ler o script principal
        script_path = "monitor_doeal_notepad.py"
        if not Path(script_path).exists():
            logging.warning("Script principal não encontrado")
            return
        
        with open(script_path, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Atualizar comentário do ID mais recente
        import re
        novo_comentario = f"# ID mais recente conhecido: {maior_id}"
        
        # Substituir o comentário existente
        padrao = r"# ID mais recente conhecido: \d+"
        if re.search(padrao, conteudo):
            novo_conteudo = re.sub(padrao, novo_comentario, conteudo)
        else:
            # Adicionar comentário se não existir
            novo_conteudo = conteudo.replace(
                "# URLs do DOE/AL para tentar",
                f"# URLs do DOE/AL para tentar\n{novo_comentario}"
            )
        
        # Salvar script atualizado
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(novo_conteudo)
        
        logging.info(f"Script principal atualizado com ID {maior_id}")
        
    except Exception as e:
        logging.error(f"Erro ao atualizar script principal: {e}")

def main():
    """
    Função principal do teste de IDs futuros.
    """
    try:
        logging.info("Iniciando teste de IDs futuros...")
        
        # Testar IDs futuros
        resultados, ids_encontrados = testar_ids_futuros_proativo()
        
        # Salvar resultados
        json_path, resumo_path = salvar_resultados_futuros(resultados, ids_encontrados)
        
        # Atualizar último ID conhecido se encontrou novos
        if ids_encontrados:
            maior_id = max(ids_encontrados)
            atualizar_ultimo_id_conhecido(maior_id)
            
            print(f"\nRESULTADO DO TESTE:")
            print(f"=" * 50)
            print(f"IDs testados: {len(resultados)}")
            print(f"IDs encontrados: {len(ids_encontrados)}")
            print(f"Maior ID encontrado: {maior_id}")
            print(f"IDs: {', '.join(map(str, ids_encontrados))}")
            print(f"\nArquivos salvos:")
            print(f"- JSON: {json_path}")
            print(f"- Resumo: {resumo_path}")
        else:
            print(f"\nNenhum novo ID encontrado.")
            print(f"Arquivos salvos:")
            print(f"- JSON: {json_path}")
            print(f"- Resumo: {resumo_path}")
        
        logging.info("Teste de IDs futuros concluído")
        
    except Exception as e:
        logging.error(f"Erro no teste de IDs futuros: {e}")
        raise

if __name__ == '__main__':
    main() 