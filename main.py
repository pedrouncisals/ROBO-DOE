# -*- coding: utf-8 -*-
"""
🚀 SISTEMA PRINCIPAL DE MONITORAMENTO DOE/AL
=============================================

Sistema completo para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas.
Integra todas as funcionalidades em uma interface unificada.

Funcionalidades:
- ✅ Monitoramento automático
- ✅ Interface desktop
- ✅ Testes de IDs
- ✅ Análise de períodos
- ✅ Notificações por Telegram
- ✅ Sistema proativo
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import threading
import json
from datetime import datetime

class DOEALSystem:
    """Sistema principal integrado DOE/AL"""
    
    def __init__(self):
        self.root = None
        self.setup_directories()
        
    def setup_directories(self):
        """Cria diretórios necessários"""
        directories = [
            'scripts/principais',
            'scripts/testes', 
            'scripts/debug',
            'scripts/configuracao',
            'docs',
            'dados',
            'logs',
            'pdfs_doeal',
            'notificacoes',
            'resultados'
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
    
    def run_script(self, script_path, description=""):
        """Executa um script Python"""
        try:
            print(f"🚀 Executando: {description or script_path}")
            result = subprocess.run(
                [sys.executable, script_path],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            if result.returncode == 0:
                print(f"✅ {description or script_path} executado com sucesso!")
                return result.stdout
            else:
                print(f"❌ Erro em {description or script_path}: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao executar {script_path}: {e}")
            return None
    
    def monitor_automatico(self):
        """Executa monitoramento automático"""
        script_path = "scripts/principais/monitor_doeal_automatico.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Monitoramento Automático")
        else:
            print("❌ Script de monitoramento automático não encontrado!")
            return None
    
    def testar_ids(self):
        """Testa IDs do DOE/AL"""
        script_path = "scripts/testes/testar_ids_doeal.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Teste de IDs")
        else:
            print("❌ Script de teste de IDs não encontrado!")
            return None
    
    def testar_ids_futuros(self):
        """Testa IDs futuros (sistema proativo)"""
        script_path = "scripts/testes/testar_ids_futuros.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Teste de IDs Futuros")
        else:
            print("❌ Script de teste de IDs futuros não encontrado!")
            return None
    
    def configurar_sistema(self):
        """Configura o sistema"""
        script_path = "scripts/configuracao/configurar_monitor.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Configuração do Sistema")
        else:
            print("❌ Script de configuração não encontrado!")
            return None
    
    def compilar_app(self):
        """Compila o aplicativo desktop"""
        script_path = "scripts/configuracao/compilar_app.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Compilação do App")
        else:
            print("❌ Script de compilação não encontrado!")
            return None
    
    def abrir_interface_desktop(self):
        """Abre a interface desktop"""
        script_path = "scripts/principais/app_doeal_desktop.py"
        if os.path.exists(script_path):
            print("🚀 Abrindo interface desktop...")
            subprocess.Popen([sys.executable, script_path])
        else:
            print("❌ Interface desktop não encontrada!")
    
    def mostrar_estatisticas(self):
        """Mostra estatísticas do sistema"""
        print("\n📊 ESTATÍSTICAS DO SISTEMA")
        print("=" * 50)
        
        # Contar arquivos por pasta
        stats = {}
        for folder in ['pdfs_doeal', 'logs', 'notificacoes', 'dados', 'resultados']:
            if os.path.exists(folder):
                files = len(list(Path(folder).glob('*')))
                stats[folder] = files
        
        for folder, count in stats.items():
            print(f"📁 {folder}: {count} arquivos")
        
        # Verificar configurações
        if os.path.exists('config.json'):
            print("✅ config.json encontrado")
        else:
            print("❌ config.json não encontrado")
        
        # Verificar logs recentes
        if os.path.exists('logs'):
            log_files = list(Path('logs').glob('*.log'))
            if log_files:
                latest_log = max(log_files, key=os.path.getctime)
                print(f"📝 Último log: {latest_log.name}")
        
        print("=" * 50)
    
    def limpar_arquivos_temporarios(self):
        """Remove arquivos temporários antigos"""
        print("🧹 Limpando arquivos temporários...")
        
        # Executar script de limpeza
        script_path = "scripts/configuracao/limpar_arquivos_temp.py"
        if os.path.exists(script_path):
            return self.run_script(script_path, "Limpeza de Arquivos Temporários")
        else:
            print("❌ Script de limpeza não encontrado!")
            return None
    
    def mostrar_menu(self):
        """Mostra menu principal"""
        while True:
            print("\n" + "="*60)
            print("🚀 SISTEMA PRINCIPAL DOE/AL - MONITORAMENTO UNCISAL")
            print("="*60)
            print("1. 🔍 Monitoramento Automático")
            print("2. 🧪 Testar IDs do DOE/AL")
            print("3. 🔮 Testar IDs Futuros (Proativo)")
            print("4. ⚙️  Configurar Sistema")
            print("5. 🖥️  Abrir Interface Desktop")
            print("6. 📊 Mostrar Estatísticas")
            print("7. 🧹 Limpar Arquivos Temporários")
            print("8. 📚 Ver Documentação")
            print("9. 🔨 Compilar Aplicativo")
            print("0. ❌ Sair")
            print("="*60)
            
            try:
                opcao = input("Escolha uma opção: ").strip()
                
                if opcao == "1":
                    self.monitor_automatico()
                elif opcao == "2":
                    self.testar_ids()
                elif opcao == "3":
                    self.testar_ids_futuros()
                elif opcao == "4":
                    self.configurar_sistema()
                elif opcao == "5":
                    self.abrir_interface_desktop()
                elif opcao == "6":
                    self.mostrar_estatisticas()
                elif opcao == "7":
                    self.limpar_arquivos_temporarios()
                elif opcao == "8":
                    self.mostrar_documentacao()
                elif opcao == "9":
                    self.compilar_app()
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
    
    def mostrar_documentacao(self):
        """Mostra documentação disponível"""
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

def main():
    """Função principal"""
    print("🚀 Iniciando Sistema Principal DOE/AL...")
    
    system = DOEALSystem()
    system.mostrar_menu()

if __name__ == "__main__":
    main() 