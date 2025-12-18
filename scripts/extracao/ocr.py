# -*- coding: utf-8 -*-
"""
Módulo para OCR de PDFs em imagem
"""

import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Tentar importar dependências opcionais
try:
    import pytesseract
    from PIL import Image
    OCR_DISPONIVEL = True
except ImportError:
    OCR_DISPONIVEL = False
    logger.warning("pytesseract ou Pillow não instalados. OCR não disponível.")

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_DISPONIVEL = True
except ImportError:
    convert_from_path = None
    PDF2IMAGE_DISPONIVEL = False
    logger.warning("pdf2image não instalado. OCR não disponível.")


class OCRProcessor:
    """Processador de OCR para PDFs em imagem"""
    
    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Inicializa o processador OCR
        
        Args:
            tesseract_cmd: Caminho do executável Tesseract (None = usar PATH)
        """
        if not OCR_DISPONIVEL:
            logger.error("OCR não disponível. Instale: pip install pytesseract Pillow")
            return
        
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
                    logger.info(f"Tesseract encontrado em: {caminho}")
                    break
    
    def esta_disponivel(self) -> bool:
        """Verifica se OCR está disponível"""
        return OCR_DISPONIVEL and PDF2IMAGE_DISPONIVEL
    
    def processar_pdf(self, caminho_pdf: str) -> Optional[str]:
        """
        Processa PDF via OCR
        
        Args:
            caminho_pdf: Caminho do arquivo PDF
            
        Returns:
            Texto extraído ou None se falhar
        """
        if not self.esta_disponivel():
            logger.error("OCR não disponível. Instale dependências: pip install pytesseract Pillow pdf2image")
            return None
        
        try:
            caminho = Path(caminho_pdf)
            if not caminho.exists():
                logger.error(f"Arquivo não encontrado: {caminho_pdf}")
                return None
            
            logger.info(f"Iniciando OCR do PDF: {caminho_pdf}")
            
            # Converter PDF para imagens
            try:
                imagens = convert_from_path(str(caminho))
            except Exception as e:
                logger.error(f"Erro ao converter PDF para imagens: {e}")
                logger.info("Dica: Instale Poppler para Windows: https://github.com/oschwartz10612/poppler-windows/releases")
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
    
    def _processar_imagem(self, imagem) -> Optional[str]:
        """
        Processa uma imagem com OCR
        
        Args:
            imagem: Objeto PIL Image
            
        Returns:
            Texto extraído ou None se falhar
        """
        try:
            # Configurar OCR para português (fallback para inglês se não disponível)
            try:
                texto = pytesseract.image_to_string(
                    imagem,
                    lang='por',
                    config='--psm 6'  # Assume bloco único de texto
                )
            except Exception:
                # Fallback para inglês se português não disponível
                logger.warning("Português não disponível no Tesseract, usando inglês")
                texto = pytesseract.image_to_string(
                    imagem,
                    lang='eng',
                    config='--psm 6'
                )
            
            return texto.strip() if texto else None
        except Exception as e:
            logger.warning(f"Erro ao processar imagem com OCR: {e}")
            return None

