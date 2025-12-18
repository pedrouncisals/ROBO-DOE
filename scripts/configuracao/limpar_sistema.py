# -*- coding: utf-8 -*-
"""
🧹 Script de Limpeza do Sistema DOE/AL
======================================

Remove arquivos temporários e organiza o sistema.
"""

import os
import time
from pathlib import Path
from datetime import datetime, timedelta

def limpar_arquivos_temporarios():
    """Remove arquivos temporários antigos"""
    print("🧹 LIMPEZA DO SISTEMA DOE/AL")
    print("=" * 50)
    
    # Configurações
    dias_limpeza = 7  # Remover arquivos mais antigos que 7 dias
    current_time = time.time()
    cutoff_time = current_time - (dias_limpeza * 24 * 60 * 60)
    
    # Arquivos para limpar
    padroes_limpeza = [
        "analise_periodo_*.py",  # Scripts de análise temporários
        "temp_*.pdf",            # PDFs temporários
        "teste_*.pdf",           # PDFs de teste
        "debug_pdf_*.pdf",       # PDFs de debug
        "texto_*.txt",           # Arquivos de texto temporários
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
    
    # Limpar logs antigos (mais de 30 dias)
    logs_dir = Path("logs")
    if logs_dir.exists():
        log_files = list(logs_dir.glob("*.log"))
        cutoff_logs = current_time - (30 * 24 * 60 * 60)  # 30 dias
        
        for log_file in log_files:
            try:
                if os.path.getctime(log_file) < cutoff_logs:
                    os.remove(log_file)
                    print(f"🗑️ Removido log antigo: {log_file.name}")
                    total_removidos += 1
            except Exception as e:
                print(f"❌ Erro ao remover log {log_file.name}: {e}")
    
    print(f"\n✅ Limpeza concluída: {total_removidos} arquivos removidos")
    return total_removidos

def organizar_pastas():
    """Organiza arquivos em suas pastas corretas"""
    print("\n📁 ORGANIZANDO PASTAS")
    print("=" * 50)
    
    # Mover arquivos para pastas corretas
    movimentos = [
        # (arquivo, pasta_destino)
        ("*.json", "dados"),
        ("*.txt", "resultados"),
        ("*.log", "logs"),
        ("*.pdf", "pdfs_doeal"),
        ("debug_*.py", "scripts/debug"),
        ("testar_*.py", "scripts/testes"),
        ("buscar_*.py", "scripts/testes"),
        ("encontrar_*.py", "scripts/testes"),
        ("ver_*.py", "scripts/debug"),
    ]
    
    total_movidos = 0
    
    for padrao, pasta_destino in movimentos:
        arquivos = list(Path('.').glob(padrao))
        pasta_dest = Path(pasta_destino)
        pasta_dest.mkdir(exist_ok=True)
        
        for arquivo in arquivos:
            try:
                # Não mover se já estiver na pasta correta
                if arquivo.parent.name != pasta_destino:
                    destino = pasta_dest / arquivo.name
                    if not destino.exists():
                        arquivo.rename(destino)
                        print(f"📁 Movido: {arquivo.name} → {pasta_destino}/")
                        total_movidos += 1
            except Exception as e:
                print(f"❌ Erro ao mover {arquivo.name}: {e}")
    
    print(f"✅ Organização concluída: {total_movidos} arquivos movidos")
    return total_movidos

def verificar_estrutura():
    """Verifica se a estrutura está correta"""
    print("\n🔍 VERIFICANDO ESTRUTURA")
    print("=" * 50)
    
    pastas_necessarias = [
        "scripts/principais",
        "scripts/testes",
        "scripts/debug", 
        "scripts/configuracao",
        "docs",
        "dados",
        "logs",
        "pdfs_doeal",
        "notificacoes",
        "resultados"
    ]
    
    arquivos_principais = [
        "main.py",
        "config.json",
        "requirements.txt",
        "README.md"
    ]
    
    # Verificar pastas
    for pasta in pastas_necessarias:
        if Path(pasta).exists():
            print(f"✅ {pasta}")
        else:
            print(f"❌ {pasta} - CRIANDO")
            Path(pasta).mkdir(parents=True, exist_ok=True)
    
    # Verificar arquivos principais
    for arquivo in arquivos_principais:
        if Path(arquivo).exists():
            print(f"✅ {arquivo}")
        else:
            print(f"❌ {arquivo} - NÃO ENCONTRADO")
    
    print("=" * 50)

def mostrar_estatisticas():
    """Mostra estatísticas do sistema"""
    print("\n📊 ESTATÍSTICAS DO SISTEMA")
    print("=" * 50)
    
    pastas = ['pdfs_doeal', 'logs', 'notificacoes', 'dados', 'resultados']
    
    for pasta in pastas:
        if Path(pasta).exists():
            arquivos = len(list(Path(pasta).glob('*')))
            print(f"📁 {pasta}: {arquivos} arquivos")
        else:
            print(f"📁 {pasta}: pasta não encontrada")
    
    # Verificar scripts principais
    scripts_principais = [
        "scripts/principais/monitor_doeal_automatico.py",
        "scripts/principais/app_doeal_desktop.py",
        "scripts/principais/monitor_uncisal_doeal.py"
    ]
    
    print("\n🔧 Scripts Principais:")
    for script in scripts_principais:
        if Path(script).exists():
            print(f"✅ {script}")
        else:
            print(f"❌ {script}")
    
    print("=" * 50)

def main():
    """Função principal"""
    print("🚀 LIMPEZA E ORGANIZAÇÃO DO SISTEMA DOE/AL")
    print("=" * 60)
    
    # 1. Verificar estrutura
    verificar_estrutura()
    
    # 2. Organizar pastas
    organizar_pastas()
    
    # 3. Limpar arquivos temporários
    limpar_arquivos_temporarios()
    
    # 4. Mostrar estatísticas
    mostrar_estatisticas()
    
    print("\n🎉 SISTEMA ORGANIZADO E LIMPO!")
    print("💡 Use 'python main.py' para executar o sistema principal")

if __name__ == "__main__":
    main() 