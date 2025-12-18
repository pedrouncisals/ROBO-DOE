# -*- coding: utf-8 -*-
"""
Teste prático do monitor melhorado
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Adicionar caminho para módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def testar_importacao_monitor():
    """Testa se o monitor melhorado pode ser importado"""
    print("=" * 60)
    print("TESTE: Importacao do Monitor Melhorado")
    print("=" * 60)
    
    try:
        # Tentar importar o monitor melhorado
        monitor_path = Path(__file__).parent.parent / "principais" / "monitor_doeal_automatico_melhorado.py"
        
        if not monitor_path.exists():
            print(f"[ERRO] Arquivo nao encontrado: {monitor_path}")
            return False
        
        print(f"[OK] Arquivo encontrado: {monitor_path.name}")
        
        # Verificar se pode importar módulos necessários
        from coleta.api_doeal import ColetorDOEAL
        from processamento.normalizacao import NormalizadorTexto
        from processamento.filtro import FiltroPalavrasChave
        from utils.validacao import calcular_hash_sha256, validar_pdf
        from extracao.pdf_parser import PDFParser
        
        print("[OK] Todos os modulos necessarios importados")
        
        # Verificar módulos opcionais
        try:
            from classificacao.classificador import ClassificadorAtos
            print("[OK] Modulo de classificacao disponivel")
        except:
            print("[AVISO] Modulo de classificacao nao disponivel (opcional)")
        
        print("\n[OK] Monitor melhorado pode ser executado!")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar monitor: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_estrutura_arquivos():
    """Verifica se todos os arquivos necessários existem"""
    print("\n" + "=" * 60)
    print("TESTE: Estrutura de Arquivos")
    print("=" * 60)
    
    arquivos_necessarios = [
        "scripts/coleta/api_doeal.py",
        "scripts/processamento/normalizacao.py",
        "scripts/processamento/filtro.py",
        "scripts/utils/validacao.py",
        "scripts/extracao/pdf_parser.py",
        "scripts/extracao/ocr.py",
        "scripts/classificacao/classificador.py",
        "scripts/principais/monitor_doeal_automatico_melhorado.py",
    ]
    
    todos_existem = True
    for arquivo in arquivos_necessarios:
        caminho = Path(arquivo)
        if caminho.exists():
            print(f"[OK] {arquivo}")
        else:
            print(f"[ERRO] {arquivo} - NAO ENCONTRADO")
            todos_existem = False
    
    return todos_existem

def testar_configuracao():
    """Verifica configurações"""
    print("\n" + "=" * 60)
    print("TESTE: Configuracao")
    print("=" * 60)
    
    # Verificar config.json
    config_path = Path("config.json")
    if config_path.exists():
        print("[OK] config.json encontrado")
    else:
        print("[AVISO] config.json nao encontrado (opcional)")
    
    # Verificar variáveis de ambiente
    import os
    telegram_token = os.getenv("TELEGRAM_TOKEN") or "SEU_TOKEN_AQUI"
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if telegram_token != "SEU_TOKEN_AQUI":
        print("[OK] Telegram configurado")
    else:
        print("[AVISO] Telegram nao configurado (opcional)")
    
    if openai_key:
        print("[OK] OPENAI_API_KEY configurada")
    else:
        print("[AVISO] OPENAI_API_KEY nao configurada (opcional para LLM)")
    
    return True

def main():
    """Executa todos os testes"""
    print("\n" + "=" * 60)
    print("TESTE PRATICO - MONITOR MELHORADO")
    print("=" * 60 + "\n")
    
    resultados = []
    
    resultados.append(("Estrutura de Arquivos", testar_estrutura_arquivos()))
    resultados.append(("Importacao do Monitor", testar_importacao_monitor()))
    resultados.append(("Configuracao", testar_configuracao()))
    
    # Resumo
    print("\n" + "=" * 60)
    print("RESUMO")
    print("=" * 60)
    
    for nome, resultado in resultados:
        status = "[OK] PASSOU" if resultado else "[ERRO] FALHOU"
        print(f"{nome}: {status}")
    
    total_passou = sum(1 for _, resultado in resultados if resultado)
    total_testes = len(resultados)
    
    print(f"\nTotal: {total_passou}/{total_testes} testes passaram")
    
    if total_passou == total_testes:
        print("\n[SUCESSO] Sistema pronto para executar!")
        print("\nPara executar o monitor melhorado:")
        print("  python scripts/principais/monitor_doeal_automatico_melhorado.py")
    else:
        print("\n[AVISO] Alguns problemas encontrados. Verifique acima.")
    
    return total_passou == total_testes

if __name__ == "__main__":
    sucesso = main()
    sys.exit(0 if sucesso else 1)

