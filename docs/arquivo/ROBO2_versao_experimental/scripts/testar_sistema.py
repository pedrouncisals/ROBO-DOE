"""
Script para testar componentes do sistema
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from dotenv import load_dotenv
from src.persistencia.database import DatabaseManager
from src.classificacao.classificador import ClassificadorAtos
from src.processamento.filtro import FiltroPalavrasChave
from src.processamento.normalizacao import NormalizadorTexto

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def testar_banco():
    """Testa conexão com banco de dados"""
    print("\n[TESTE] Banco de Dados")
    print("-" * 40)
    try:
        db = DatabaseManager()
        if db.verificar_conexao():
            print("✓ Conexão com banco de dados: OK")
            return True
        else:
            print("✗ Conexão com banco de dados: FALHOU")
            return False
    except Exception as e:
        print(f"✗ Erro: {e}")
        return False

def testar_classificador():
    """Testa classificador LLM"""
    print("\n[TESTE] Classificador LLM")
    print("-" * 40)
    try:
        import os
        provider = os.getenv("LLM_PROVIDER", "openai")
        model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
        elif provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
        else:
            api_key = None
        
        if not api_key:
            print("⚠ Chave de API não configurada")
            return False
        
        classificador = ClassificadorAtos(provider=provider, model=model, api_key=api_key)
        
        texto_teste = """
        PORTARIA Nº 123/2024
        
        O REITOR DA UNIVERSIDADE ESTADUAL DE CIÊNCIAS DA SAÚDE DE ALAGOAS - UNCISAL,
        no uso de suas atribuições legais,
        
        RESOLVE:
        
        Nomear o Sr. João Silva para o cargo de Diretor Administrativo.
        
        Maceió, 15 de janeiro de 2024.
        """
        
        categorias = ["Nomeação", "Exoneração", "Designação", "Lei", "Decreto", "Portaria", "Edital", "Reajuste / Subsídio / Remuneração", "Outros"]
        resultado = classificador.classificar(texto_teste, categorias)
        
        if resultado:
            print("✓ Classificador LLM: OK")
            print(f"  Tipo de ato detectado: {resultado.get('tipo_ato')}")
            return True
        else:
            print("✗ Classificador LLM: FALHOU")
            return False
    except Exception as e:
        print(f"✗ Erro: {e}")
        return False

def testar_filtro():
    """Testa filtro de palavras-chave"""
    print("\n[TESTE] Filtro de Palavras-chave")
    print("-" * 40)
    try:
        palavras_chave = ["UNCISAL", "Universidade Estadual de Ciências da Saúde"]
        filtro = FiltroPalavrasChave(palavras_chave)
        
        texto_teste = """
        Este é um texto sobre a UNCISAL.
        A Universidade Estadual de Ciências da Saúde de Alagoas está localizada em Maceió.
        """
        
        trechos = filtro.filtrar_trechos(texto_teste)
        
        if trechos:
            print("✓ Filtro de palavras-chave: OK")
            print(f"  Trechos encontrados: {len(trechos)}")
            return True
        else:
            print("✗ Filtro de palavras-chave: FALHOU")
            return False
    except Exception as e:
        print(f"✗ Erro: {e}")
        return False

def testar_normalizacao():
    """Testa normalizador de texto"""
    print("\n[TESTE] Normalizador de Texto")
    print("-" * 40)
    try:
        normalizador = NormalizadorTexto()
        
        texto_teste = "Este   é   um   texto   com   espaços   múltiplos.\n\n\nE quebras de linha excessivas."
        texto_normalizado = normalizador.normalizar(texto_teste)
        
        if texto_normalizado:
            print("✓ Normalizador de texto: OK")
            return True
        else:
            print("✗ Normalizador de texto: FALHOU")
            return False
    except Exception as e:
        print(f"✗ Erro: {e}")
        return False

def main():
    """Função principal"""
    load_dotenv()
    
    print("=" * 60)
    print("TESTE DO SISTEMA DE ANÁLISE DO DOE-AL")
    print("=" * 60)
    
    resultados = []
    
    resultados.append(("Banco de Dados", testar_banco()))
    resultados.append(("Filtro de Palavras-chave", testar_filtro()))
    resultados.append(("Normalizador de Texto", testar_normalizacao()))
    resultados.append(("Classificador LLM", testar_classificador()))
    
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for nome, resultado in resultados:
        status = "✓ OK" if resultado else "✗ FALHOU"
        print(f"{nome}: {status}")
    
    todos_ok = all(r[1] for r in resultados)
    
    if todos_ok:
        print("\n✓ Todos os testes passaram!")
        return 0
    else:
        print("\n✗ Alguns testes falharam. Verifique a configuração.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

