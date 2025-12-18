"""
Módulo para OCR de PDFs em imagem
"""

import logging
import os
from pathlib import Path
from typing import Optional
import pytesseract
from PIL import Image

try:
    from pdf2image import convert_from_path
except ImportError:
    convert_from_path = None

logger = logging.getLogger(__name__)


class OCRProcessor:
    """Processador de OCR para PDFs em imagem"""
    
    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Inicializa o processador OCR
        
        Args:
            tesseract_cmd: Caminho do executável Tesseract (None = usar PATH)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        elif os.name == 'nt':  # Windows
            # Tentar caminho padrão do Windows
            caminhos_padrao = [
                r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            ]
            for caminho in caminhos_padrao:
                if os.path.exists(caminho):
                    pytesseract.pytesseract.tesseract_cmd = caminho
                    break
    
    def processar_pdf(self, caminho_pdf: str) -> Optional[str]:
        """
        Processa PDF via OCR
        
        Args:
            caminho_pdf: Caminho do arquivo PDF
            
        Returns:
            Texto extraído ou None se falhar
        """
        try:
            caminho = Path(caminho_pdf)
            if not caminho.exists():
                logger.error(f"Arquivo não encontrado: {caminho_pdf}")
                return None
            
            logger.info(f"Iniciando OCR do PDF: {caminho_pdf}")
            
            # Converter PDF para imagens
            if convert_from_path is None:
                logger.error("pdf2image não está instalado. Instale com: pip install pdf2image")
                return None
            
            try:
                imagens = convert_from_path(str(caminho))
            except Exception as e:
                logger.error(f"Erro ao converter PDF para imagens: {e}")
                return None
            
            if not imagens:
                logger.error("Nenhuma imagem gerada do PDF")
                return None
            
            logger.info(f"PDF convertido em {len(imagens)} página(s)")
            
            # Processar cada página com OCR
            textos_paginas = []
            for i, imagem in enumerate(imagens):
                logger.debug(f"Processando página {i+1}/{len(imagens)}")
                texto_pagina = self._processar_imagem(imagem)
                if texto_pagina:
                    textos_paginas.append(texto_pagina)
            
            if textos_paginas:
                texto_completo = "\n\n".join(textos_paginas)
                logger.info(f"OCR concluído: {len(texto_completo)} caracteres extraídos")
                return texto_completo
            else:
                logger.warning("Nenhum texto extraído via OCR")
                return None
                
        except Exception as e:
            logger.error(f"Erro no processamento OCR: {e}", exc_info=True)
            return None
    
    def _processar_imagem(self, imagem: Image.Image) -> Optional[str]:
        """
        Processa uma imagem com OCR
        
        Args:
            imagem: Objeto PIL Image
            
        Returns:
            Texto extraído ou None se falhar
        """
        try:
            # Configurar OCR para português
            texto = pytesseract.image_to_string(
                imagem,
                lang='por',
                config='--psm 6'  # Assume bloco único de texto
            )
            return texto.strip() if texto else None
        except Exception as e:
            logger.warning(f"Erro ao processar imagem com OCR: {e}")
            return None

