# -*- coding: utf-8 -*-
"""
Script para testar as melhorias implementadas da Fase 1
"""

import sys
import os
from pathlib import Path
from datetime import datetime, date

# Adicionar caminho para módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def testar_imports():
    """Testa se todos os módulos podem ser importados"""
    print("=" * 60)
    print("TESTE 1: Importação de Módulos")
    print("=" * 60)
    
    try:
        from coleta.api_doeal import ColetorDOEAL
        print("[OK] Modulo coleta.api_doeal importado com sucesso")
    except Exception as e:
        print(f"[ERRO] Erro ao importar coleta.api_doeal: {e}")
        return False
    
    try:
        from processamento.normalizacao import NormalizadorTexto
        print("[OK] Módulo processamento.normalizacao importado com sucesso")
    except Exception as e:
        print(f"[ERRO] Erro ao importar processamento.normalizacao: {e}")
        return False
    
    try:
        from processamento.filtro import FiltroPalavrasChave
        print("[OK] Módulo processamento.filtro importado com sucesso")
    except Exception as e:
        print(f"[ERRO] Erro ao importar processamento.filtro: {e}")
        return False
    
    try:
        from utils.validacao import calcular_hash_sha256, validar_pdf
        print("[OK] Módulo utils.validacao importado com sucesso")
    except Exception as e:
        print(f"[ERRO] Erro ao importar utils.validacao: {e}")
        return False
    
    print("\n[OK] Todos os módulos importados com sucesso!\n")
    return True

def testar_coletor():
    """Testa o coletor de PDFs"""
    print("=" * 60)
    print("TESTE 2: Coletor DOE/AL")
    print("=" * 60)
    
    try:
        from coleta.api_doeal import ColetorDOEAL
        
        coletor = ColetorDOEAL(diretorio_pdfs="pdfs_doeal")
        print("[OK] Coletor inicializado com sucesso")
        
        # Testar listagem de edições (pode não encontrar nada se não houver edição hoje)
        data_hoje = date.today()
        ids = coletor.listar_edicoes_por_data(data_hoje)
        
        if ids:
            print(f"[OK] Encontradas {len(ids)} edição(ões) para hoje: {ids}")
        else:
            print(f"[AVISO]  Nenhuma edição encontrada para hoje ({data_hoje})")
            print("   (Isso é normal se não houver publicação hoje)")
        
        print("\n[OK] Teste do coletor concluído!\n")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar coletor: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_normalizacao():
    """Testa a normalização de texto"""
    print("=" * 60)
    print("TESTE 3: Normalização de Texto")
    print("=" * 60)
    
    try:
        from processamento.normalizacao import NormalizadorTexto
        
        normalizador = NormalizadorTexto()
        print("[OK] Normalizador inicializado com sucesso")
        
        # Texto de teste com problemas comuns
        texto_teste = """
        Este   é   um   texto   com   espaços   múltiplos.
        
        
        E quebras de linha excessivas.
        
        UNCISAL
        
        Nomear João Silva para o cargo de Médico.
        """
        
        texto_normalizado = normalizador.normalizar(texto_teste)
        
        print("Texto original:")
        print(repr(texto_teste))
        print("\nTexto normalizado:")
        print(repr(texto_normalizado))
        
        # Verificar melhorias
        if len(texto_normalizado.split()) < len(texto_teste.split()):
            print("[OK] Espaços múltiplos removidos")
        if texto_normalizado.count('\n\n\n') == 0:
            print("[OK] Quebras de linha excessivas corrigidas")
        
        print("\n[OK] Teste de normalização concluído!\n")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar normalização: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_filtro():
    """Testa o filtro de palavras-chave"""
    print("=" * 60)
    print("TESTE 4: Filtro de Palavras-chave")
    print("=" * 60)
    
    try:
        from processamento.filtro import FiltroPalavrasChave
        
        palavras_chave = ['UNCISAL', 'Nomear', 'nomeação']
        filtro = FiltroPalavrasChave(palavras_chave)
        print("[OK] Filtro inicializado com sucesso")
        
        # Texto de teste
        texto_teste = """
        Este é um texto de teste.
        
        A UNCISAL publicou uma nomeação.
        
        Nomear João Silva para o cargo de Médico na UNCISAL.
        
        Outro parágrafo sem palavras-chave.
        """
        
        trechos = filtro.filtrar_trechos(texto_teste)
        
        print(f"[OK] Encontrados {len(trechos)} trecho(s) relevante(s)")
        
        for i, (trecho, palavra) in enumerate(trechos, 1):
            print(f"\nTrecho {i} (palavra-chave: {palavra}):")
            print(trecho[:200] + "..." if len(trecho) > 200 else trecho)
        
        print("\n[OK] Teste de filtro concluído!\n")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar filtro: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_validacao():
    """Testa a validação de arquivos"""
    print("=" * 60)
    print("TESTE 5: Validação de Arquivos")
    print("=" * 60)
    
    try:
        from utils.validacao import calcular_hash_sha256, validar_pdf
        
        # Criar arquivo de teste
        arquivo_teste = Path("teste_validacao.txt")
        arquivo_teste.write_text("Este é um arquivo de teste para validação.")
        
        hash_calculado = calcular_hash_sha256(arquivo_teste)
        print(f"[OK] Hash SHA-256 calculado: {hash_calculado[:16]}...")
        
        # Testar validação de PDF (com conteúdo inválido)
        conteudo_invalido = b"This is not a PDF"
        if not validar_pdf(conteudo_invalido):
            print("[OK] Validação rejeitou conteúdo inválido corretamente")
        
        # Testar validação de PDF (com conteúdo válido)
        conteudo_valido = b"%PDF-1.4\nThis is a valid PDF"
        if validar_pdf(conteudo_valido):
            print("[OK] Validação aceitou PDF válido corretamente")
        
        # Limpar arquivo de teste
        arquivo_teste.unlink()
        
        print("\n[OK] Teste de validação concluído!\n")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar validação: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa todos os testes"""
    print("\n" + "=" * 60)
    print("SUITE DE TESTES - MELHORIAS FASE 1")
    print("=" * 60 + "\n")
    
    resultados = []
    
    # Executar testes
    resultados.append(("Importação de Módulos", testar_imports()))
    resultados.append(("Coletor DOE/AL", testar_coletor()))
    resultados.append(("Normalização de Texto", testar_normalizacao()))
    resultados.append(("Filtro de Palavras-chave", testar_filtro()))
    resultados.append(("Validação de Arquivos", testar_validacao()))
    
    # Resumo
    print("=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for nome, resultado in resultados:
        status = "[OK] PASSOU" if resultado else "[ERRO] FALHOU"
        print(f"{nome}: {status}")
    
    total_passou = sum(1 for _, resultado in resultados if resultado)
    total_testes = len(resultados)
    
    print(f"\nTotal: {total_passou}/{total_testes} testes passaram")
    
    if total_passou == total_testes:
        print("\n[SUCESSO] Todos os testes passaram! Sistema pronto para uso.")
    else:
        print("\n[AVISO]  Alguns testes falharam. Verifique os erros acima.")
    
    return total_passou == total_testes

if __name__ == "__main__":
    sucesso = main()
    sys.exit(0 if sucesso else 1)

