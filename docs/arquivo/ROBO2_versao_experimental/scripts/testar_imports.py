"""
Script para testar se todos os imports estão funcionando
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import sys
import io

# Configurar encoding UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("Testando imports...")

try:
    print("[OK] sys")
    from dotenv import load_dotenv
    print("[OK] dotenv")
    import requests
    print("[OK] requests")
    import PyPDF2
    print("[OK] PyPDF2")
    import pdfplumber
    print("[OK] pdfplumber")
    import pytesseract
    print("[OK] pytesseract")
    from PIL import Image
    print("[OK] PIL")
    import yaml
    print("[OK] yaml")
    from sqlalchemy import create_engine
    print("[OK] sqlalchemy")
    import psycopg2
    print("[OK] psycopg2")
    from PyQt5.QtWidgets import QApplication
    print("[OK] PyQt5")
    
    print("\n[SUCESSO] Todos os imports funcionando!")
    print("\nTestando modulos do projeto...")
    
    from src.persistencia.database import DatabaseManager
    print("[OK] DatabaseManager")
    
    from src.coleta.doe_al import ColetorDOEAL
    print("[OK] ColetorDOEAL")
    
    from src.interface.main_window import MainWindow
    print("[OK] MainWindow")
    
    print("\n[TUDO OK] Pode executar a aplicacao desktop!")
    
except ImportError as e:
    print(f"\n[ERRO] Erro de import: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n[ERRO] Erro: {e}")
    sys.exit(1)

