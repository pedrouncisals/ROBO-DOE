# -*- coding: utf-8 -*-
"""
📋 CRIADOR DE ATALHO PARA ÁREA DE TRABALHO
===========================================

Copia o arquivo .bat para a área de trabalho
para facilitar o acesso ao sistema DOE/AL.
"""

import os
import shutil
from pathlib import Path

def copiar_para_desktop():
    """Copia o arquivo .bat para a área de trabalho"""
    desktop = Path.home() / "Desktop"
    origem = Path("DOEAL_UNCISAL_Launcher.bat")
    
    if not origem.exists():
        print("❌ ERRO: DOEAL_UNCISAL_Launcher.bat não encontrado!")
        print("💡 Certifique-se de que o arquivo existe na pasta atual")
        return False
    
    destino = desktop / "DOEAL_UNCISAL_Launcher.bat"
    
    try:
        shutil.copy2(origem, destino)
        print(f"✅ Atalho copiado para: {destino}")
        return True
    except Exception as e:
        print(f"❌ Erro ao copiar: {e}")
        return False

def criar_atalho_alternativo():
    """Cria um atalho alternativo com ícone"""
    desktop = Path.home() / "Desktop"
    
    # Criar um arquivo .vbs para executar com ícone
    vbs_path = desktop / "DOEAL_UNCISAL.vbs"
    vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
Set oShellLink = WshShell.CreateShortcut("{desktop}\\DOEAL UNCISAL.lnk")
oShellLink.TargetPath = "{os.getcwd()}\\DOEAL_UNCISAL_Launcher.bat"
oShellLink.WorkingDirectory = "{os.getcwd()}"
oShellLink.Description = "Sistema de Monitoramento DOE/AL - UNCISAL"
oShellLink.Save
'''
    
    try:
        with open(vbs_path, 'w', encoding='utf-8') as f:
            f.write(vbs_content)
        
        # Executar o VBS para criar o atalho
        os.system(f'cscript //nologo "{vbs_path}"')
        os.remove(vbs_path)  # Remover o arquivo VBS temporário
        
        print(f"✅ Atalho com ícone criado na área de trabalho")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar atalho com ícone: {e}")
        return False

def mostrar_instrucoes():
    """Mostra instruções de uso"""
    print("\n🎉 ATALHO CRIADO COM SUCESSO!")
    print("=" * 50)
    print("📁 Localização:")
    desktop = Path.home() / "Desktop"
    print(f"   - Atalho: {desktop / 'DOEAL_UNCISAL_Launcher.bat'}")
    print(f"   - Pasta do projeto: {os.getcwd()}")
    print("\n💡 Como usar:")
    print("   1. Clique duas vezes no arquivo .bat na área de trabalho")
    print("   2. O sistema será iniciado automaticamente")
    print("   3. Use o menu para configurar e executar funcionalidades")
    print("\n🔧 Funcionalidades disponíveis:")
    print("   - Monitoramento automático")
    print("   - Testes de IDs")
    print("   - Interface desktop")
    print("   - Configuração do sistema")
    print("   - Estatísticas")
    print("   - Limpeza automática")
    print("\n⚠️  IMPORTANTE:")
    print("   - O atalho deve estar na mesma pasta do projeto")
    print("   - Mantenha toda a estrutura de pastas intacta")
    print("   - Configure as notificações em config.json")

def main():
    """Função principal"""
    print("📋 CRIADOR DE ATALHO DOE/AL")
    print("=" * 50)
    
    # Verificar se estamos no diretório correto
    if not os.path.exists("main.py"):
        print("❌ ERRO: Execute este script na pasta do projeto DOE/AL!")
        print("💡 Certifique-se de que main.py está na mesma pasta")
        return
    
    # Copiar arquivo .bat para desktop
    if copiar_para_desktop():
        # Tentar criar atalho com ícone
        criar_atalho_alternativo()
        
        # Mostrar instruções
        mostrar_instrucoes()
    else:
        print("❌ Erro ao criar atalho")

if __name__ == "__main__":
    main() 