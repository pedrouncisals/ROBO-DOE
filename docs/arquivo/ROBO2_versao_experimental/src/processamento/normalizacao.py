"""
Módulo para normalização de texto extraído
"""

import re
import logging
from typing import List

logger = logging.getLogger(__name__)


class NormalizadorTexto:
    """Normalizador de texto extraído de PDFs"""
    
    def __init__(self):
        """Inicializa o normalizador"""
        pass
    
    def normalizar(self, texto: str) -> str:
        """
        Normaliza texto extraído de PDF
        
        Args:
            texto: Texto bruto extraído
            
        Returns:
            Texto normalizado
        """
        if not texto:
            return ""
        
        # Remover caracteres de controle
        texto = self._remover_caracteres_controle(texto)
        
        # Corrigir quebras de linha excessivas
        texto = self._corrigir_quebras_linha(texto)
        
        # Normalizar espaços em branco
        texto = self._normalizar_espacos(texto)
        
        # Corrigir acentuação comum de OCR
        texto = self._corrigir_acentuacao_ocr(texto)
        
        # Remover linhas muito curtas (provavelmente ruído)
        texto = self._remover_linhas_ruido(texto)
        
        return texto.strip()
    
    def _remover_caracteres_controle(self, texto: str) -> str:
        """Remove caracteres de controle"""
        # Manter apenas caracteres imprimíveis e quebras de linha
        texto = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', texto)
        return texto
    
    def _corrigir_quebras_linha(self, texto: str) -> str:
        """Corrige quebras de linha excessivas"""
        # Substituir múltiplas quebras de linha por dupla quebra
        texto = re.sub(r'\n{3,}', '\n\n', texto)
        # Remover quebras no meio de palavras (comum em OCR)
        # Padrão: palavra quebrada com hífen no final da linha
        texto = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', texto)
        return texto
    
    def _normalizar_espacos(self, texto: str) -> str:
        """Normaliza espaços em branco"""
        # Remover espaços múltiplos
        texto = re.sub(r' +', ' ', texto)
        # Remover espaços no início/fim de linhas
        linhas = [linha.strip() for linha in texto.split('\n')]
        return '\n'.join(linha for linha in linhas if linha)
    
    def _corrigir_acentuacao_ocr(self, texto: str) -> str:
        """Corrige erros comuns de acentuação em OCR"""
        # Correções comuns de OCR em português
        correcoes = {
            'ã': ['a', 'a'],
            'á': ['a'],
            'à': ['a'],
            'â': ['a'],
            'é': ['e'],
            'ê': ['e'],
            'í': ['i'],
            'ó': ['o'],
            'ô': ['o'],
            'õ': ['o'],
            'ú': ['u'],
            'ç': ['c'],
        }
        # Nota: Implementação básica - pode ser expandida
        return texto
    
    def _remover_linhas_ruido(self, texto: str) -> str:
        """Remove linhas muito curtas que provavelmente são ruído"""
        linhas = texto.split('\n')
        linhas_filtradas = []
        
        for linha in linhas:
            linha = linha.strip()
            # Manter linhas vazias (separadores) e linhas com conteúdo significativo
            if not linha or len(linha) >= 10:
                linhas_filtradas.append(linha)
            # Manter linhas curtas que parecem ser números ou datas
            elif re.match(r'^[\d\s\-/\.]+$', linha):
                linhas_filtradas.append(linha)
        
        return '\n'.join(linhas_filtradas)
    
    def dividir_em_trechos(self, texto: str, tamanho_maximo: int = 5000) -> List[str]:
        """
        Divide texto em trechos menores para processamento
        
        Args:
            texto: Texto completo
            tamanho_maximo: Tamanho máximo de cada trecho
            
        Returns:
            Lista de trechos
        """
        if len(texto) <= tamanho_maximo:
            return [texto]
        
        trechos = []
        linhas = texto.split('\n')
        trecho_atual = []
        tamanho_atual = 0
        
        for linha in linhas:
            tamanho_linha = len(linha) + 1  # +1 para quebra de linha
            
            if tamanho_atual + tamanho_linha > tamanho_maximo and trecho_atual:
                trechos.append('\n'.join(trecho_atual))
                trecho_atual = [linha]
                tamanho_atual = tamanho_linha
            else:
                trecho_atual.append(linha)
                tamanho_atual += tamanho_linha
        
        if trecho_atual:
            trechos.append('\n'.join(trecho_atual))
        
        return trechos

