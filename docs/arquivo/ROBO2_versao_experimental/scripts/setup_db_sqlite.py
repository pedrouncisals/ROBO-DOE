"""
Script para criar banco SQLite (não precisa PostgreSQL)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from src.persistencia.database_sqlite import DatabaseManager

logging.basicConfig(level=logging.INFO)

def main():
    print("Criando banco SQLite...")
    db = DatabaseManager()
    db.criar_tabelas()
    print("Banco SQLite criado com sucesso em: data/doe_al_uncisal.db")

if __name__ == "__main__":
    main()

