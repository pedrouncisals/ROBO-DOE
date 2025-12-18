"""
Script para consultar atos armazenados no banco de dados
"""

import sys
from pathlib import Path
from datetime import datetime, date, timedelta

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from dotenv import load_dotenv
from src.persistencia.database import DatabaseManager
from src.persistencia.repositorio import RepositorioAtos

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """Função principal"""
    load_dotenv()
    
    db_manager = DatabaseManager()
    sessao = db_manager.obter_sessao()
    repositorio = RepositorioAtos(sessao)
    
    try:
        # Estatísticas gerais
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS DO SISTEMA")
        print("=" * 60)
        
        contagem_por_tipo = repositorio.contar_atos_por_tipo()
        print("\nAtos por tipo:")
        for tipo, count in sorted(contagem_por_tipo.items(), key=lambda x: x[1], reverse=True):
            print(f"  {tipo}: {count}")
        
        # Últimos 10 atos
        print("\n" + "=" * 60)
        print("ÚLTIMOS 10 ATOS PROCESSADOS")
        print("=" * 60)
        
        atos = repositorio.listar_atos(limite=10)
        
        for i, ato in enumerate(atos, 1):
            print(f"\n{i}. {ato.tipo_ato}")
            if ato.numero_ato:
                print(f"   Número: {ato.numero_ato}")
            if ato.data_publicacao:
                print(f"   Data: {ato.data_publicacao}")
            if ato.resumo:
                print(f"   Resumo: {ato.resumo[:200]}...")
            if ato.pessoas:
                pessoas_str = ", ".join([p.nome for p in ato.pessoas])
                print(f"   Pessoas: {pessoas_str}")
        
        # Atos dos últimos 7 dias
        print("\n" + "=" * 60)
        print("ATOS DOS ÚLTIMOS 7 DIAS")
        print("=" * 60)
        
        data_inicio = date.today() - timedelta(days=7)
        atos_recentes = repositorio.listar_atos(data_inicio=data_inicio)
        
        print(f"\nTotal: {len(atos_recentes)} ato(s)")
        
        for ato in atos_recentes[:5]:  # Mostrar apenas 5
            print(f"\n- {ato.tipo_ato} ({ato.data_publicacao})")
            if ato.resumo:
                print(f"  {ato.resumo[:150]}...")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        logger.error(f"Erro ao consultar atos: {e}", exc_info=True)
    finally:
        sessao.close()

if __name__ == "__main__":
    main()

