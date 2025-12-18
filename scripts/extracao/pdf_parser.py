# -*- coding: utf-8 -*-
"""
Módulo para extração de texto de PDFs com fallback para OCR
"""

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import pdfplumber
    PDFPLUMBER_DISPONIVEL = True
except ImportError:
    PDFPLUMBER_DISPONIVEL = False
    logger.warning("pdfplumber não instalado. Instale com: pip install pdfplumber")

try:
    from .ocr import OCRProcessor
    OCR_DISPONIVEL = True
except ImportError:
    OCR_DISPONIVEL = False
    logger.warning("OCR não disponível")


class PDFParser:
    """Parser para extração de texto de PDFs com fallback para OCR"""
    
    def __init__(self, forcar_ocr: bool = False):
        """
        Inicializa o parser
        
        Args:
            forcar_ocr: Se True, força uso de OCR mesmo se PDF tiver texto
        """
        self.forcar_ocr = forcar_ocr
        self.ocr_processor = None
        
        if OCR_DISPONIVEL:
            try:
                self.ocr_processor = OCRProcessor()
            except Exception as e:
                logger.warning(f"Não foi possível inicializar OCR: {e}")
    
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
            if not self.forcar_ocr and PDFPLUMBER_DISPONIVEL:
                texto = self._extrair_texto_direto(caminho)
                if texto and len(texto.strip()) > 100:
                    logger.info(f"Texto extraído diretamente do PDF: {len(texto)} caracteres")
                    return texto
                else:
                    logger.warning("PDF parece ser imagem ou não contém texto suficiente")
            
            # Se falhar ou forçar OCR, usar OCR
            if self.ocr_processor and self.ocr_processor.esta_disponivel():
                logger.info("Tentando extração via OCR...")
                texto = self.ocr_processor.processar_pdf(caminho_pdf)
                
                if texto:
                    logger.info(f"Texto extraído via OCR: {len(texto)} caracteres")
                    return texto
                else:
                    logger.error("Falha na extração de texto (direta e OCR)")
                    return None
            else:
                logger.warning("OCR não disponível. PDF pode ser imagem.")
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
                for page_num, page in enumerate(pdf.pages):
                    try:
                        text = page.extract_text()
                        if text:
                            texto_parts.append(text)
                    except Exception as e:
                        logger.warning(f"Erro ao extrair página {page_num + 1}: {e}")
                        continue
            
            if texto_parts:
                return '\n\n'.join(texto_parts)
            else:
                return None
                
        except Exception as e:
            logger.warning(f"Erro ao extrair texto direto: {e}")
            return None

