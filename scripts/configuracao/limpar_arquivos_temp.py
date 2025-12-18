# -*- coding: utf-8 -*-
"""
🧹 LIMPEZA AUTOMÁTICA DE ARQUIVOS TEMPORÁRIOS
==============================================

Remove arquivos temporários gerados pelo sistema.
"""

import os
import time
from pathlib import Path
from datetime import datetime, timedelta

def limpar_arquivos_temporarios():
    """Remove arquivos temporários antigos"""
    print("🧹 LIMPEZA AUTOMÁTICA DE ARQUIVOS TEMPORÁRIOS")
    print("=" * 60)
    
    # Configurações
    dias_limpeza = 1  # Remover arquivos mais antigos que 1 dia
    current_time = time.time()
    cutoff_time = current_time - (dias_limpeza * 24 * 60 * 60)
    
    # Padrões de arquivos temporários
    padroes_limpeza = [
        "analise_periodo_*.py",  # Scripts de análise temporários
        "temp_*.pdf",            # PDFs temporários
        "teste_*.pdf",           # PDFs de teste
        "debug_pdf_*.pdf",       # PDFs de debug
        "texto_*.txt",           # Arquivos de texto temporários
        "teste_correcao.py",     # Scripts de teste
    ]
    
    total_removidos = 0
    
    for padrao in padroes_limpeza:
        arquivos = list(Path('.').glob(padrao))
        for arquivo in arquivos:
            try:
                if os.path.getctime(arquivo) < cutoff_time:
                    os.remove(arquivo)
                    print(f"🗑️ Removido: {arquivo.name}")
                    total_removidos += 1
            except Exception as e:
                print(f"❌ Erro ao remover {arquivo.name}: {e}")
    
    print(f"\n✅ Limpeza concluída: {total_removidos} arquivos removidos")
    return total_removidos

def verificar_arquivos_temp():
    """Verifica quantos arquivos temporários existem"""
    print("\n📊 VERIFICANDO ARQUIVOS TEMPORÁRIOS")
    print("=" * 50)
    
    padroes = [
        "analise_periodo_*.py",
        "temp_*.pdf", 
        "teste_*.pdf",
        "debug_pdf_*.pdf",
        "texto_*.txt"
    ]
    
    total_temp = 0
    for padrao in padroes:
        arquivos = list(Path('.').glob(padrao))
        if arquivos:
            print(f"📁 {padrao}: {len(arquivos)} arquivos")
            total_temp += len(arquivos)
    
    if total_temp == 0:
        print("✅ Nenhum arquivo temporário encontrado")
    else:
        print(f"📊 Total de arquivos temporários: {total_temp}")
    
    return total_temp

def main():
    """Função principal"""
    print("🧹 SISTEMA DE LIMPEZA AUTOMÁTICA")
    print("=" * 50)
    
    # Verificar arquivos temporários
    total_temp = verificar_arquivos_temp()
    
    if total_temp > 0:
        # Perguntar se deve limpar
        resposta = input("\n💡 Deseja limpar os arquivos temporários? (s/n): ").lower()
        if resposta in ['s', 'sim', 'y', 'yes']:
            limpar_arquivos_temporarios()
        else:
            print("❌ Limpeza cancelada")
    else:
        print("✅ Nenhum arquivo para limpar")

if __name__ == "__main__":
    main() 