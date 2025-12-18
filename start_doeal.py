# -*- coding: utf-8 -*-
"""
🚀 INICIADOR DO SISTEMA DOE/AL
===============================

Script de inicialização que será compilado para .exe
Funciona como um atalho para o sistema principal.
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import json

def verificar_dependencias():
    """Verifica se as dependências estão instaladas"""
    try:
        import requests
        import pdfplumber
        import urllib3
        return True
    except ImportError as e:
        return False, str(e)

def verificar_configuracao():
    """Verifica se o config.json existe e está válido"""
    config_path = Path("config.json")
    if not config_path.exists():
        return False, "config.json não encontrado"
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Verificar se as configurações básicas estão presentes
        if 'telegram' not in config:
            return False, "Configuração do Telegram não encontrada"
        
        return True
    except Exception as e:
        return False, f"Erro ao ler config.json: {e}"

def mostrar_menu_inicial():
    """Mostra menu inicial com opções"""
    print("\n" + "="*60)
    print("🚀 SISTEMA DOE/AL - MONITORAMENTO UNCISAL")
    print("="*60)
    print("1. 🚀 Iniciar Sistema Principal")
    print("2. ⚙️  Configurar Sistema")
    print("3. 🧪 Testar IDs do DOE/AL")
    print("4. 🔮 Testar IDs Futuros (Proativo)")
    print("5. 🖥️  Abrir Interface Desktop")
    print("6. 📊 Mostrar Estatísticas")
    print("7. 🧹 Limpar Sistema")
    print("8. 📚 Ver Documentação")
    print("9. 🔧 Verificar Configuração")
    print("0. ❌ Sair")
    print("="*60)

def executar_comando(comando, descricao=""):
    """Executa um comando Python"""
    try:
        print(f"🚀 Executando: {descricao or comando}")
        
        # Verificar se o arquivo existe
        if not os.path.exists(comando):
            print(f"❌ Arquivo não encontrado: {comando}")
            return False
        
        # Executar o comando
        result = subprocess.run(
            [sys.executable, comando],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        
        if result.returncode == 0:
            print(f"✅ {descricao or comando} executado com sucesso!")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"❌ Erro em {descricao or comando}: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao executar {comando}: {e}")
        return False

def verificar_sistema():
    """Verifica se o sistema está configurado corretamente"""
    print("🔍 VERIFICANDO SISTEMA DOE/AL")
    print("=" * 50)
    
    # Verificar dependências
    deps_ok = verificar_dependencias()
    if deps_ok is True:
        print("✅ Dependências instaladas")
    else:
        print(f"❌ Dependências faltando: {deps_ok[1]}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    
    # Verificar configuração
    config_ok = verificar_configuracao()
    if config_ok is True:
        print("✅ Configuração válida")
    else:
        print(f"❌ Configuração inválida: {config_ok[1]}")
        print("💡 Execute a opção 2 para configurar")
        return False
    
    # Verificar arquivos principais
    arquivos_principais = [
        "main.py",
        "scripts/principais/monitor_doeal_automatico.py",
        "scripts/principais/app_doeal_desktop.py"
    ]
    
    for arquivo in arquivos_principais:
        if os.path.exists(arquivo):
            print(f"✅ {arquivo}")
        else:
            print(f"❌ {arquivo} - NÃO ENCONTRADO")
            return False
    
    print("=" * 50)
    print("🎉 Sistema verificado e pronto para uso!")
    return True

def mostrar_estatisticas():
    """Mostra estatísticas do sistema"""
    print("\n📊 ESTATÍSTICAS DO SISTEMA")
    print("=" * 50)
    
    pastas = ['pdfs_doeal', 'logs', 'notificacoes', 'dados', 'resultados']
    
    for pasta in pastas:
        if os.path.exists(pasta):
            arquivos = len(list(Path(pasta).glob('*')))
            print(f"📁 {pasta}: {arquivos} arquivos")
        else:
            print(f"📁 {pasta}: pasta não encontrada")
    
    # Verificar logs recentes
    if os.path.exists('logs'):
        log_files = list(Path('logs').glob('*.log'))
        if log_files:
            latest_log = max(log_files, key=os.path.getctime)
            print(f"📝 Último log: {latest_log.name}")
    
    print("=" * 50)

def main():
    """Função principal"""
    print("🚀 INICIADOR DO SISTEMA DOE/AL")
    print("=" * 60)
    
    # Verificar se estamos no diretório correto
    if not os.path.exists("main.py"):
        print("❌ ERRO: Execute este arquivo na pasta do projeto DOE/AL!")
        print("💡 Certifique-se de que main.py está na mesma pasta")
        input("Pressione Enter para sair...")
        return
    
    # Verificar sistema
    if not verificar_sistema():
        print("\n⚠️  Sistema não está configurado corretamente!")
        print("💡 Use a opção 2 para configurar o sistema")
    
    # Menu principal
    while True:
        mostrar_menu_inicial()
        
        try:
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                # Iniciar sistema principal
                if executar_comando("main.py", "Sistema Principal"):
                    print("✅ Sistema iniciado com sucesso!")
                else:
                    print("❌ Erro ao iniciar sistema")
                    
            elif opcao == "2":
                # Configurar sistema
                executar_comando("scripts/configuracao/configurar_monitor.py", "Configuração")
                
            elif opcao == "3":
                # Testar IDs
                executar_comando("scripts/testes/testar_ids_doeal.py", "Teste de IDs")
                
            elif opcao == "4":
                # Testar IDs futuros
                executar_comando("scripts/testes/testar_ids_futuros.py", "Teste de IDs Futuros")
                
            elif opcao == "5":
                # Interface desktop
                executar_comando("scripts/principais/app_doeal_desktop.py", "Interface Desktop")
                
            elif opcao == "6":
                # Estatísticas
                mostrar_estatisticas()
                
            elif opcao == "7":
                # Limpar sistema
                executar_comando("scripts/configuracao/limpar_sistema.py", "Limpeza do Sistema")
                
            elif opcao == "8":
                # Ver documentação
                print("\n📚 DOCUMENTAÇÃO DISPONÍVEL")
                print("=" * 50)
                docs_dir = Path("docs")
                if docs_dir.exists():
                    md_files = list(docs_dir.glob("*.md"))
                    if md_files:
                        for i, doc in enumerate(md_files, 1):
                            print(f"{i}. 📄 {doc.stem}")
                        print("\n💡 Para ler: abra os arquivos .md em um editor de texto")
                    else:
                        print("❌ Nenhuma documentação encontrada")
                else:
                    print("❌ Pasta de documentação não encontrada")
                print("=" * 50)
                
            elif opcao == "9":
                # Verificar configuração
                verificar_sistema()
                
            elif opcao == "0":
                print("👋 Saindo do sistema...")
                break
                
            else:
                print("❌ Opção inválida!")
                
        except KeyboardInterrupt:
            print("\n👋 Saindo do sistema...")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")
        
        # Pausa entre comandos
        if opcao != "0":
            input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    main() 