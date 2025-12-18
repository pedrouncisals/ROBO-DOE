"""
Módulo para extração de texto de PDFs
"""

import logging
from pathlib import Path
from typing import Optional
import pdfplumber
import PyPDF2

logger = logging.getLogger(__name__)


class PDFParser:
    """Parser para extração de texto de PDFs"""
    
    def __init__(self, forcar_ocr: bool = False):
        """
        Inicializa o parser
        
        Args:
            forcar_ocr: Se True, força uso de OCR mesmo se PDF tiver texto
        """
        self.forcar_ocr = forcar_ocr
    
    def extrair_texto(self, caminho_pdf: str) -> Optional[str]:
        """
        Extrai texto de um PDF
        
        Args:
            caminho_pdf: Caminho do arquivo PDF
            
        Returns:
            Texto extraído ou None se falhar
        """
        caminho = Path(caminho_pdf)
        if not caminho.exists():
            logger.error(f"Arquivo não encontrado: {caminho_pdf}")
            return None
        
        try:
            # Tentar extração direta primeiro (mais rápido)
            if not self.forcar_ocr:
                texto = self._extrair_texto_direto(caminho)
                if texto and len(texto.strip()) > 100:
                    logger.info(f"Texto extraído diretamente do PDF: {len(texto)} caracteres")
                    return texto
                else:
                    logger.warning("PDF parece ser imagem ou não contém texto suficiente")
            
            # Se falhar ou forçar OCR, usar OCR
            logger.info("Tentando extração via OCR...")
            from .ocr import OCRProcessor
            ocr = OCRProcessor()
            texto = ocr.processar_pdf(caminho_pdf)
            
            if texto:
                logger.info(f"Texto extraído via OCR: {len(texto)} caracteres")
                return texto
            else:
                logger.error("Falha na extração de texto (direta e OCR)")
                return None
                
        except Exception as e:
            logger.error(f"Erro ao extrair texto do PDF: {e}", exc_info=True)
            return None
    
    def _extrair_texto_direto(self, caminho: Path) -> Optional[str]:
        """
        Extrai texto diretamente de PDF text-based
        
        Args:
            caminho: Caminho do arquivo PDF
            
        Returns:
            Texto extraído ou None se falhar
        """
        try:
            # Tentar com pdfplumber primeiro (melhor qualidade)
            texto_parts = []
            with pdfplumber.open(caminho) as pdf:
                for pagina in pdf.pages:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_parts.append(texto_pagina)
            
            if texto_parts:
                return "\n\n".join(texto_parts)
            
            # Fallback para PyPDF2
            texto_parts = []
            with open(caminho, 'rb') as arquivo:
                leitor = PyPDF2.PdfReader(arquivo)
                for pagina in leitor.pages:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_parts.append(texto_pagina)
            
            if texto_parts:
                return "\n\n".join(texto_parts)
            
            return None
            
        except Exception as e:
            logger.warning(f"Erro na extração direta: {e}")
            return None
    
    def verificar_se_pdf_texto(self, caminho_pdf: str) -> bool:
        """
        Verifica se PDF contém texto ou é apenas imagem
        
        Args:
            caminho_pdf: Caminho do arquivo PDF
            
        Returns:
            True se PDF contém texto, False caso contrário
        """
        try:
            caminho = Path(caminho_pdf)
            with pdfplumber.open(caminho) as pdf:
                primeira_pagina = pdf.pages[0]
                texto = primeira_pagina.extract_text()
                return texto is not None and len(texto.strip()) > 50
        except Exception:
            return False

