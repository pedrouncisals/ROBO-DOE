# -*- coding: utf-8 -*-
"""
Módulo para filtro primário por palavras-chave
"""

import logging
import re
from typing import List, Tuple

logger = logging.getLogger(__name__)


class FiltroPalavrasChave:
    """Filtro primário por palavras-chave institucionais"""
    
    def __init__(self, palavras_chave: List[str]):
        """
        Inicializa o filtro
        
        Args:
            palavras_chave: Lista de palavras-chave para filtrar
        """
        self.palavras_chave = palavras_chave
        # Criar padrões de busca (case-insensitive)
        self.padroes = [re.compile(re.escape(palavra), re.IGNORECASE) 
                       for palavra in palavras_chave]
    
    def filtrar_trechos(self, texto: str, tamanho_minimo: int = 50) -> List[Tuple[str, str]]:
        """
        Filtra trechos do texto que contenham palavras-chave
        
        Args:
            texto: Texto completo para filtrar
            tamanho_minimo: Tamanho mínimo do trecho (caracteres)
            
        Returns:
            Lista de tuplas (trecho, palavra_chave_encontrada)
        """
        trechos_encontrados = []
        
        if not texto:
            return trechos_encontrados
        
        # Dividir texto em parágrafos ou seções
        # Tentar dividir por quebras duplas de linha primeiro
        secoes = re.split(r'\n\s*\n', texto)
        
        # Se não houver seções claras, dividir por linhas
        if len(secoes) == 1:
            # Tentar dividir por padrões comuns de documentos oficiais
            secoes = re.split(r'(?=\n\s*(?:Art\.|Parágrafo|DECRETO|PORTARIA|LEI|EDITAL))', texto, flags=re.IGNORECASE)
        
        for secao in secoes:
            secao = secao.strip()
            if len(secao) < tamanho_minimo:
                continue
            
            # Verificar se contém alguma palavra-chave
            palavra_encontrada = self._verificar_palavras_chave(secao)
            
            if palavra_encontrada:
                # Expandir contexto ao redor (adicionar parágrafos adjacentes)
                trecho_expandido = self._expandir_contexto(secao, texto)
                trechos_encontrados.append((trecho_expandido, palavra_encontrada))
                logger.debug(f"Trecho encontrado com palavra-chave '{palavra_encontrada}': {len(trecho_expandido)} caracteres")
        
        logger.info(f"Total de {len(trechos_encontrados)} trecho(s) encontrado(s) com palavras-chave")
        return trechos_encontrados
    
    def _verificar_palavras_chave(self, texto: str) -> str:
        """
        Verifica se texto contém alguma palavra-chave
        
        Args:
            texto: Texto para verificar
            
        Returns:
            Primeira palavra-chave encontrada ou None
        """
        for i, padrao in enumerate(self.padroes):
            if padrao.search(texto):
                return self.palavras_chave[i]
        return None
    
    def _expandir_contexto(self, trecho: str, texto_completo: str, linhas_contexto: int = 5) -> str:
        """
        Expande contexto ao redor do trecho encontrado
        
        Args:
            trecho: Trecho encontrado
            texto_completo: Texto completo
            linhas_contexto: Número de linhas de contexto para adicionar
            
        Returns:
            Trecho expandido
        """
        # Encontrar posição do trecho no texto completo
        posicao = texto_completo.find(trecho)
        
        if posicao == -1:
            return trecho
        
        # Encontrar início e fim considerando contexto
        linhas_antes = texto_completo[:posicao].split('\n')
        linhas_depois = texto_completo[posicao + len(trecho):].split('\n')
        
        inicio_contexto = max(0, len(linhas_antes) - linhas_contexto)
        fim_contexto = min(len(linhas_depois), linhas_contexto)
        
        linhas_trecho = trecho.split('\n')
        linhas_expandidas = (
            linhas_antes[inicio_contexto:] + 
            linhas_trecho + 
            linhas_depois[:fim_contexto]
        )
        
        return '\n'.join(linhas_expandidas)

