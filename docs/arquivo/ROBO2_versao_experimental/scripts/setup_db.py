"""
Script para configuração inicial do banco de dados
"""

import sys
import os
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from dotenv import load_dotenv
from src.persistencia.database import DatabaseManager

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """Função principal"""
    load_dotenv()
    
    logger.info("Iniciando configuração do banco de dados...")
    
    try:
        db_manager = DatabaseManager()
        
        # Verificar conexão
        if not db_manager.verificar_conexao():
            logger.error("Não foi possível conectar ao banco de dados")
            logger.error("Verifique as variáveis de ambiente:")
            logger.error("  - DB_HOST")
            logger.error("  - DB_PORT")
            logger.error("  - DB_NAME")
            logger.error("  - DB_USER")
            logger.error("  - DB_PASSWORD")
            sys.exit(1)
        
        logger.info("Conexão com banco de dados estabelecida")
        
        # Criar tabelas
        logger.info("Criando tabelas...")
        db_manager.criar_tabelas()
        
        logger.info("Banco de dados configurado com sucesso!")
        
    except Exception as e:
        logger.error(f"Erro ao configurar banco de dados: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()

