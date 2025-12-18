# -*- coding: utf-8 -*-
"""
Módulo para validação de arquivos e dados
"""

import hashlib
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def calcular_hash_sha256(caminho_arquivo: Path) -> str:
    """
    Calcula hash SHA-256 de um arquivo
    
    Args:
        caminho_arquivo: Caminho do arquivo
        
    Returns:
        Hash SHA-256 em hexadecimal
    """
    sha256_hash = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        logger.error(f"Erro ao calcular hash do arquivo {caminho_arquivo}: {e}")
        return ""


def validar_pdf(conteudo: bytes) -> bool:
    """
    Valida se o conteúdo é um PDF válido verificando a assinatura
    
    Args:
        conteudo: Conteúdo binário do arquivo
        
    Returns:
        True se for PDF válido, False caso contrário
    """
    if not conteudo:
        return False
    
    # Verificar assinatura PDF: %PDF
    if not conteudo.startswith(b'%PDF'):
        logger.warning("Arquivo não possui assinatura PDF válida")
        return False
    
    return True


def verificar_duplicata(caminho_arquivo: Path, hash_arquivo: str, 
                       diretorio: Path) -> bool:
    """
    Verifica se já existe um arquivo com o mesmo hash no diretório
    
    Args:
        caminho_arquivo: Caminho do arquivo a verificar
        hash_arquivo: Hash SHA-256 do arquivo
        diretorio: Diretório onde procurar duplicatas
        
    Returns:
        True se encontrar duplicata, False caso contrário
    """
    if not diretorio.exists():
        return False
    
    for arquivo_existente in diretorio.glob("*.pdf"):
        if arquivo_existente == caminho_arquivo:
            continue
        
        try:
            hash_existente = calcular_hash_sha256(arquivo_existente)
            if hash_existente == hash_arquivo:
                logger.info(f"Duplicata encontrada: {arquivo_existente} (hash: {hash_arquivo[:16]}...)")
                return True
        except Exception as e:
            logger.warning(f"Erro ao verificar duplicata em {arquivo_existente}: {e}")
            continue
    
    return False

