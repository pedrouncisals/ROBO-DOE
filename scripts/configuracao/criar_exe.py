# -*- coding: utf-8 -*-
"""
🔨 COMPILADOR DE EXECUTÁVEL DOE/AL
===================================

Compila o start_doeal.py em um arquivo .exe
que pode ser colocado na área de trabalho.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def verificar_pyinstaller():
    """Verifica se o PyInstaller está instalado"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False

def instalar_pyinstaller():
    """Instala o PyInstaller se necessário"""
    print("📦 Instalando PyInstaller...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                      check=True, capture_output=True)
        print("✅ PyInstaller instalado com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar PyInstaller: {e}")
        return False

def criar_spec_file():
    """Cria arquivo .spec para o PyInstaller"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['start_doeal.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'requests',
        'pdfplumber', 
        'urllib3',
        'tkinter',
        'pathlib',
        'json',
        'subprocess',
        'sys',
        'os'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='DOEAL_UNCISAL_Launcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None
)
'''
    
    with open('DOEAL_Launcher.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Arquivo .spec criado")

def compilar_exe():
    """Compila o executável"""
    print("🔨 Compilando executável...")
    
    try:
        # Usar o arquivo .spec
        result = subprocess.run([
            sys.executable, "-m", "PyInstaller", 
            "--onefile", 
            "--console",
            "--name=DOEAL_UNCISAL_Launcher",
            "start_doeal.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Executável compilado com sucesso!")
            return True
        else:
            print(f"❌ Erro na compilação: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao compilar: {e}")
        return False

def copiar_para_area_trabalho():
    """Copia o executável para a área de trabalho"""
    desktop = Path.home() / "Desktop"
    exe_origem = Path("dist/DOEAL_UNCISAL_Launcher.exe")
    
    if exe_origem.exists():
        exe_destino = desktop / "DOEAL_UNCISAL_Launcher.exe"
        
        try:
            shutil.copy2(exe_origem, exe_destino)
            print(f"✅ Executável copiado para: {exe_destino}")
            return True
        except Exception as e:
            print(f"❌ Erro ao copiar para área de trabalho: {e}")
            return False
    else:
        print("❌ Executável não encontrado em dist/")
        return False

def criar_atalho_area_trabalho():
    """Cria um atalho na área de trabalho"""
    desktop = Path.home() / "Desktop"
    atalho_path = desktop / "DOEAL UNCISAL.lnk"
    
    # Criar arquivo .bat como alternativa
    bat_path = desktop / "DOEAL_UNCISAL.bat"
    bat_content = f'''@echo off
cd /d "{os.getcwd()}"
python start_doeal.py
pause
'''
    
    try:
        with open(bat_path, 'w', encoding='utf-8') as f:
            f.write(bat_content)
        print(f"✅ Atalho .bat criado: {bat_path}")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar atalho: {e}")
        return False

def limpar_arquivos_temp():
    """Remove arquivos temporários da compilação"""
    pastas_limpar = ['build', '__pycache__']
    arquivos_limpar = ['DOEAL_Launcher.spec']
    
    for pasta in pastas_limpar:
        if os.path.exists(pasta):
            try:
                shutil.rmtree(pasta)
                print(f"🗑️ Removido: {pasta}")
            except:
                pass
    
    for arquivo in arquivos_limpar:
        if os.path.exists(arquivo):
            try:
                os.remove(arquivo)
                print(f"🗑️ Removido: {arquivo}")
            except:
                pass

def main():
    """Função principal"""
    print("🔨 COMPILADOR DE EXECUTÁVEL DOE/AL")
    print("=" * 50)
    
    # Verificar se o arquivo start_doeal.py existe
    if not os.path.exists("start_doeal.py"):
        print("❌ ERRO: start_doeal.py não encontrado!")
        print("💡 Certifique-se de que o arquivo existe na pasta atual")
        return
    
    # 1. Verificar/instalar PyInstaller
    if not verificar_pyinstaller():
        if not instalar_pyinstaller():
            print("❌ Não foi possível instalar o PyInstaller")
            return
    
    # 2. Criar arquivo .spec
    criar_spec_file()
    
    # 3. Compilar executável
    if compilar_exe():
        # 4. Copiar para área de trabalho
        if copiar_para_area_trabalho():
            print("\n🎉 EXECUTÁVEL CRIADO COM SUCESSO!")
            print("=" * 50)
            print("📁 Localização:")
            print(f"   - Executável: {Path.home() / 'Desktop' / 'DOEAL_UNCISAL_Launcher.exe'}")
            print("   - Pasta do projeto: " + os.getcwd())
            print("\n💡 Como usar:")
            print("   1. Clique duas vezes no executável na área de trabalho")
            print("   2. Use o menu para configurar e executar o sistema")
            print("   3. O executável deve estar na mesma pasta do projeto")
            
            # 5. Criar atalho alternativo
            criar_atalho_area_trabalho()
            
            # 6. Limpar arquivos temporários
            limpar_arquivos_temp()
        else:
            print("❌ Erro ao copiar para área de trabalho")
    else:
        print("❌ Erro na compilação")

if __name__ == "__main__":
    main() 