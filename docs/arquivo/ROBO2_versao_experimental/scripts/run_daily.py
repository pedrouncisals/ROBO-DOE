"""
Script para execução diária do pipeline
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from dotenv import load_dotenv
from src.pipeline.executor import PipelineExecutor

# Configurar logging
log_dir = Path("data/logs")
log_dir.mkdir(parents=True, exist_ok=True)

log_file = log_dir / f"doe_al_{datetime.now().strftime('%Y%m%d')}.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Função principal"""
    load_dotenv()
    
    logger.info("=" * 60)
    logger.info("Iniciando execução diária do pipeline DOE-AL")
    logger.info(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        executor = PipelineExecutor()
        sucesso = executor.executar()
        
        if sucesso:
            logger.info("Execução concluída com sucesso")
            sys.exit(0)
        else:
            logger.error("Execução concluída com erros")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Erro fatal na execução: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()

