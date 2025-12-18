"""
Módulo para coleta de PDFs do Diário Oficial do Estado de Alagoas (DOE-AL)

Este módulo utiliza a API pública do DOE-AL para:
1. Listar edições disponíveis por data
2. Baixar PDFs de cada edição usando seus IDs únicos

A API do DOE-AL está disponível em:
- Base URL: https://diario.imprensaoficial.al.gov.br/apinova/api
- Listagem: /editions?date={YYYY-MM-DD}
- Download: /editions/downloadPdf/{ID}
"""

import os
import hashlib
import logging
import requests
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Tuple, List

logger = logging.getLogger(__name__)


class ColetorDOEAL:
    """Coletor de documentos do Diário Oficial do Estado de Alagoas"""
    
    def __init__(self, base_url: str, diretorio_pdfs: str):
        """
        Inicializa o coletor
        
        Args:
            base_url: URL base do DOE-AL (ex: https://diario.imprensaoficial.al.gov.br)
            diretorio_pdfs: Diretório para armazenar PDFs
        """
        self.base_url = base_url.rstrip('/')
        self.diretorio_pdfs = Path(diretorio_pdfs)
        self.diretorio_pdfs.mkdir(parents=True, exist_ok=True)
        
        # URL base da API do DOE-AL
        self.api_base_url = "https://diario.imprensaoficial.al.gov.br/apinova/api"
        
    def listar_edicoes_por_data(self, data: date) -> List[int]:
        """
        Consulta a API do DOE-AL para listar IDs de edições disponíveis em uma data
        
        O DOE-AL pode ter múltiplas edições no mesmo dia (normal, suplemento, extra).
        Este método retorna todos os IDs de edição para a data informada.
        
        Args:
            data: Data para consultar edições (datetime.date)
            
        Returns:
            Lista de IDs de edição (inteiros). Lista vazia se nenhuma edição encontrada.
        """
        try:
            # Formatar data no formato esperado pela API: YYYY-MM-DD
            data_str = data.strftime("%Y-%m-%d")
            
            # Endpoint de listagem de edições por data
            # Padrão inferido: /apinova/api/editions?date={YYYY-MM-DD}
            url = f"{self.api_base_url}/editions"
            params = {"date": data_str}
            
            logger.info(f"Consultando edições para data {data_str}: {url}")
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            # A API deve retornar JSON com lista de edições
            dados = response.json()
            
            # Extrair IDs das edições
            # A estrutura pode variar, então tentamos múltiplos formatos
            ids_edicoes = []
            
            if isinstance(dados, list):
                # Se retorna lista direta de objetos
                for edicao in dados:
                    if isinstance(edicao, dict):
                        # Tentar diferentes campos possíveis para ID (case-insensitive)
                        edition_id = (
                            edicao.get('id') or 
                            edicao.get('editionId') or 
                            edicao.get('Id') or
                            edicao.get('ID') or
                            edicao.get('edition_id')
                        )
                        if edition_id:
                            try:
                                ids_edicoes.append(int(edition_id))
                            except (ValueError, TypeError):
                                logger.warning(f"ID de edição inválido ignorado: {edition_id}")
            elif isinstance(dados, dict):
                # Se retorna objeto com lista dentro
                # Tentar diferentes chaves possíveis
                edicoes = (
                    dados.get('editions') or 
                    dados.get('data') or 
                    dados.get('items') or 
                    dados.get('results') or
                    []
                )
                
                if not isinstance(edicoes, list):
                    # Se não for lista, pode ser um único objeto
                    edicoes = [edicoes] if edicoes else []
                
                for edicao in edicoes:
                    if isinstance(edicao, dict):
                        edition_id = (
                            edicao.get('id') or 
                            edicao.get('editionId') or 
                            edicao.get('Id') or
                            edicao.get('ID') or
                            edicao.get('edition_id')
                        )
                        if edition_id:
                            try:
                                ids_edicoes.append(int(edition_id))
                            except (ValueError, TypeError):
                                logger.warning(f"ID de edição inválido ignorado: {edition_id}")
            
            if not ids_edicoes:
                logger.warning(f"Nenhum ID de edição encontrado na resposta da API para {data_str}")
                logger.debug(f"Estrutura da resposta: {type(dados)} - {str(dados)[:500]}")
            else:
                logger.info(f"Encontradas {len(ids_edicoes)} edição(ões) para {data_str}: {ids_edicoes}")
            
            return ids_edicoes
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Nenhuma edição encontrada para data {data_str}")
                return []
            logger.error(f"Erro HTTP ao listar edições: {e}")
            return []
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro de conexão ao listar edições: {e}")
            return []
        except (KeyError, ValueError, TypeError) as e:
            logger.error(f"Erro ao processar resposta da API: {e}")
            logger.debug(f"Resposta recebida: {dados if 'dados' in locals() else 'N/A'}")
            return []
        except Exception as e:
            logger.error(f"Erro inesperado ao listar edições: {e}", exc_info=True)
            return []
    
    def baixar_pdf_por_id(self, edition_id: int) -> Optional[bytes]:
        """
        Baixa o PDF de uma edição específica usando seu ID
        
        Args:
            edition_id: ID da edição
            
        Returns:
            Conteúdo binário do PDF ou None se falhar
        """
        try:
            # Endpoint de download: /apinova/api/editions/downloadPdf/{ID}
            url = f"{self.api_base_url}/editions/downloadPdf/{edition_id}"
            
            logger.info(f"Baixando PDF da edição {edition_id}: {url}")
            
            response = requests.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            # Verificar se é realmente um PDF
            content_type = response.headers.get('Content-Type', '').lower()
            if 'pdf' not in content_type and not content_type.startswith('application/octet-stream'):
                logger.warning(f"Content-Type inesperado para edição {edition_id}: {content_type}")
            
            # Baixar conteúdo
            conteudo = response.content
            
            # Validar que é um PDF (verificar assinatura PDF: %PDF)
            if not conteudo.startswith(b'%PDF'):
                logger.error(f"Arquivo baixado não parece ser um PDF válido (edição {edition_id})")
                return None
            
            logger.info(f"PDF da edição {edition_id} baixado com sucesso: {len(conteudo)} bytes")
            return conteudo
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Edição {edition_id} não encontrada (404)")
            elif e.response.status_code >= 500:
                logger.error(f"Erro do servidor ao baixar edição {edition_id}: {e}")
            else:
                logger.error(f"Erro HTTP ao baixar edição {edition_id}: {e}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro de conexão ao baixar edição {edition_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Erro inesperado ao baixar edição {edition_id}: {e}", exc_info=True)
            return None
    
    def baixar_pdf(self, data: Optional[datetime] = None) -> Optional[Tuple[str, str]]:
        """
        Baixa o(s) PDF(s) do diário oficial para uma data específica
        
        Este método:
        1. Lista todas as edições disponíveis para a data
        2. Baixa todas as edições encontradas
        3. Retorna a primeira edição (normal) para manter compatibilidade com o pipeline
        
        Se houver múltiplas edições (normal, suplemento, extra), todas serão baixadas,
        mas apenas a primeira será retornada para processamento imediato.
        
        Args:
            data: Data do diário (padrão: hoje). Pode ser datetime ou date.
            
        Returns:
            Tupla (caminho_arquivo, hash_sha256) da primeira edição ou None se falhar
        """
        if data is None:
            data = datetime.now()
        
        # Converter datetime para date se necessário
        if isinstance(data, datetime):
            data_date = data.date()
        else:
            data_date = data
        
        try:
            # 1. Listar edições disponíveis para a data
            ids_edicoes = self.listar_edicoes_por_data(data_date)
            
            if not ids_edicoes:
                logger.warning(f"Nenhuma edição encontrada para data {data_date}")
                return None
            
            logger.info(f"Processando {len(ids_edicoes)} edição(ões) para {data_date}")
            
            # 2. Baixar todas as edições
            caminhos_baixados = []
            
            for idx, edition_id in enumerate(ids_edicoes):
                # Baixar PDF
                conteudo_pdf = self.baixar_pdf_por_id(edition_id)
                
                if not conteudo_pdf:
                    logger.warning(f"Falha ao baixar edição {edition_id}, continuando...")
                    continue
                
                # Nomear arquivo
                # Se múltiplas edições, adicionar sufixo: doe-al_YYYY-MM-DD_edicao_N.pdf
                if len(ids_edicoes) > 1:
                    nome_arquivo = f"doe-al_{data_date.strftime('%Y-%m-%d')}_edicao_{idx+1}_id{edition_id}.pdf"
                else:
                    nome_arquivo = f"doe-al_{data_date.strftime('%Y-%m-%d')}.pdf"
                
                caminho_arquivo = self.diretorio_pdfs / nome_arquivo
                
                # Verificar se já existe (evitar re-download)
                if caminho_arquivo.exists():
                    logger.info(f"PDF já existe: {caminho_arquivo}")
                    hash_existente = self._calcular_hash(caminho_arquivo)
                    caminhos_baixados.append((str(caminho_arquivo), hash_existente))
                    continue
                
                # Salvar PDF
                with open(caminho_arquivo, 'wb') as f:
                    f.write(conteudo_pdf)
                
                # Calcular hash SHA-256
                hash_sha256 = self._calcular_hash(caminho_arquivo)
                
                logger.info(f"PDF salvo: {caminho_arquivo} (Hash: {hash_sha256[:16]}...)")
                caminhos_baixados.append((str(caminho_arquivo), hash_sha256))
            
            if not caminhos_baixados:
                logger.error(f"Nenhum PDF foi baixado com sucesso para {data_date}")
                return None
            
            # 3. Retornar primeira edição (normal) para compatibilidade com pipeline
            # O pipeline atual processa uma edição por vez
            caminho_primeiro, hash_primeiro = caminhos_baixados[0]
            
            if len(caminhos_baixados) > 1:
                logger.info(f"Múltiplas edições baixadas ({len(caminhos_baixados)}). "
                          f"Pipeline processará a primeira: {caminho_primeiro}")
                logger.info(f"Outras edições disponíveis: {[c[0] for c in caminhos_baixados[1:]]}")
            
            return caminho_primeiro, hash_primeiro
            
        except Exception as e:
            logger.error(f"Erro inesperado ao baixar PDF: {e}", exc_info=True)
            return None
    
    def _calcular_hash(self, caminho_arquivo: Path) -> str:
        """
        Calcula hash SHA-256 de um arquivo
        
        Args:
            caminho_arquivo: Caminho do arquivo
            
        Returns:
            Hash SHA-256 em hexadecimal
        """
        sha256_hash = hashlib.sha256()
        with open(caminho_arquivo, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def verificar_pdf_existente(self, data: datetime) -> Optional[str]:
        """
        Verifica se PDF já existe para uma data
        
        Verifica tanto o arquivo padrão quanto edições múltiplas.
        
        Args:
            data: Data do diário (datetime ou date)
            
        Returns:
            Caminho do primeiro arquivo encontrado ou None
        """
        # Converter para date se necessário
        if isinstance(data, datetime):
            data_date = data.date()
        else:
            data_date = data
        
        data_str = data_date.strftime('%Y-%m-%d')
        
        # Verificar arquivo padrão primeiro
        nome_arquivo_padrao = f"doe-al_{data_str}.pdf"
        caminho_padrao = self.diretorio_pdfs / nome_arquivo_padrao
        
        if caminho_padrao.exists():
            return str(caminho_padrao)
        
        # Verificar edições múltiplas (padrão: doe-al_YYYY-MM-DD_edicao_N_id*.pdf)
        padrao_edicoes = f"doe-al_{data_str}_edicao_*_id*.pdf"
        edicoes_encontradas = list(self.diretorio_pdfs.glob(padrao_edicoes))
        
        if edicoes_encontradas:
            # Retornar a primeira encontrada (ordem alfabética)
            return str(sorted(edicoes_encontradas)[0])
        
        return None

