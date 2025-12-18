# -*- coding: utf-8 -*-
"""
Script para compilar o aplicativo DOE/AL em executável (.exe)
Usa PyInstaller para criar um arquivo executável standalone.
"""

import os
import subprocess
import sys
from pathlib import Path

def instalar_pyinstaller():
    """Instala o PyInstaller se não estiver instalado."""
    try:
        import PyInstaller
        print("✅ PyInstaller já está instalado")
        return True
    except ImportError:
        print("📦 Instalando PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller instalado com sucesso")
            return True
        except Exception as e:
            print(f"❌ Erro ao instalar PyInstaller: {e}")
            return False

def criar_spec_file():
    """Cria arquivo .spec para o PyInstaller."""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['app_doeal_desktop.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('monitor_doeal_notepad.py', '.'),
        ('testar_ids_futuros.py', '.'),
        ('requirements.txt', '.'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.scrolledtext',
        'tkinter.messagebox',
        'threading',
        'subprocess',
        'json',
        'pathlib',
        'datetime',
        'requests',
        'pdfplumber',
        'urllib3',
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
    name='Monitor_DOEAL_UNCISAL',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
'''
    
    with open('app_doeal.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Arquivo .spec criado")

def compilar_app():
    """Compila o aplicativo usando PyInstaller."""
    print("🔨 Compilando aplicativo...")
    
    try:
        # Usar arquivo .spec personalizado
        result = subprocess.run([
            sys.executable, "-m", "PyInstaller", 
            "--clean", "--onefile", "--windowed",
            "app_doeal.spec"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Aplicativo compilado com sucesso!")
            print("📁 Executável criado em: dist/Monitor_DOEAL_UNCISAL.exe")
            return True
        else:
            print(f"❌ Erro na compilação: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao compilar: {e}")
        return False

def criar_instalador():
    """Cria um instalador simples."""
    print("📦 Criando instalador...")
    
    # Criar pasta de distribuição
    dist_dir = Path("dist")
    dist_dir.mkdir(exist_ok=True)
    
    # Criar arquivo README
    readme_content = """# Monitor DOE/AL - UNCISAL

## Instalação

1. Execute o arquivo `Monitor_DOEAL_UNCISAL.exe`
2. O aplicativo será aberto automaticamente
3. Clique em "🔍 Monitorar DOE/AL" para executar o monitoramento

## Funcionalidades

- 🔍 Monitorar DOE/AL: Executa o monitoramento completo
- 🧪 Testar IDs Futuros: Testa IDs futuros do DOE/AL
- 📋 Ver Histórico: Mostra histórico de execuções
- 🗑️ Limpar: Limpa a área de output

## Requisitos

- Windows 10 ou superior
- Conexão com internet
- Permissões de administrador (para agendamento)

## Suporte

Em caso de problemas, verifique:
1. Conexão com internet
2. Permissões de arquivo
3. Antivírus (pode bloquear o executável)

## Autor

Pedro Vasconcelos
Versão: 1.0
"""
    
    with open(dist_dir / "README.txt", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    # Criar arquivo de configuração
    config_content = """[Configuração]
# Configurações do Monitor DOE/AL

[Monitoramento]
# Horário padrão de execução (formato 24h)
horario_padrao = 14:00

# Intervalo de verificação (em minutos)
intervalo_verificacao = 60

# Número de IDs futuros para testar
ids_futuros_teste = 10

[Notificações]
# Abrir notepad automaticamente
abrir_notepad = True

# Salvar notificações
salvar_notificacoes = True

[Logs]
# Nível de log (DEBUG, INFO, WARNING, ERROR)
nivel_log = INFO

# Manter logs por (dias)
manter_logs_dias = 30
"""
    
    with open(dist_dir / "config.ini", "w", encoding="utf-8") as f:
        f.write(config_content)
    
    print("✅ Instalador criado em: dist/")

def main():
    """Função principal."""
    print("🔨 COMPILADOR DE APLICATIVO DOE/AL")
    print("=" * 50)
    
    # Verificar se o app existe
    if not os.path.exists("app_doeal_desktop.py"):
        print("❌ Erro: app_doeal_desktop.py não encontrado!")
        return
    
    # Instalar PyInstaller
    if not instalar_pyinstaller():
        return
    
    # Criar arquivo .spec
    criar_spec_file()
    
    # Compilar aplicativo
    if compilar_app():
        # Criar instalador
        criar_instalador()
        
        print("\n🎉 COMPILAÇÃO CONCLUÍDA!")
        print("=" * 50)
        print("📁 Arquivos criados:")
        print("   - dist/Monitor_DOEAL_UNCISAL.exe (executável)")
        print("   - dist/README.txt (instruções)")
        print("   - dist/config.ini (configurações)")
        print("\n🚀 Para usar:")
        print("   1. Vá para a pasta 'dist'")
        print("   2. Execute 'Monitor_DOEAL_UNCISAL.exe'")
        print("   3. Clique em '🔍 Monitorar DOE/AL'")
    else:
        print("\n❌ COMPILAÇÃO FALHOU!")
        print("Verifique os erros acima e tente novamente.")

if __name__ == '__main__':
    main() 