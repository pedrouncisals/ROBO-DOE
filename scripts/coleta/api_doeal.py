# -*- coding: utf-8 -*-
"""
Módulo para coleta de PDFs do Diário Oficial do Estado de Alagoas (DOE/AL)
usando a API pública.

Este módulo utiliza a API pública do DOE/AL para:
1. Listar edições disponíveis por data
2. Baixar PDFs de cada edição usando seus IDs únicos
3. Validar integridade dos PDFs
"""

import os
import hashlib
import logging
import requests
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Tuple, List
import urllib3

# Desabilita avisos de SSL para URLs problemáticas
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)


class ColetorDOEAL:
    """Coletor de documentos do Diário Oficial do Estado de Alagoas"""
    
    def __init__(self, diretorio_pdfs: str = "pdfs_doeal"):
        """
        Inicializa o coletor
        
        Args:
            diretorio_pdfs: Diretório para armazenar PDFs
        """
        self.diretorio_pdfs = Path(diretorio_pdfs)
        self.diretorio_pdfs.mkdir(parents=True, exist_ok=True)
        
        # URL base da API do DOE/AL
        self.api_base_url = "https://diario.imprensaoficial.al.gov.br/apinova/api"
        
    def listar_edicoes_por_data(self, data: date) -> List[int]:
        """
        Consulta a API do DOE/AL para listar IDs de edições disponíveis em uma data
        
        O DOE/AL pode ter múltiplas edições no mesmo dia (normal, suplemento, extra).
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
            url = f"{self.api_base_url}/editions"
            params = {"date": data_str}
            
            logger.info(f"Consultando edições para data {data_str}: {url}")
            
            response = requests.get(url, params=params, timeout=30, verify=False)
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
                logger.warning(f"Endpoint de listagem não disponível (404). Usando método alternativo de descoberta de IDs...")
                # Fallback: tentar descobrir IDs testando sequencialmente
                # Primeiro tenta descobrir o ID mais recente, depois busca ao redor dele
                id_recente = self._descobrir_id_mais_recente()
                return self._descobrir_ids_por_teste_sequencial(id_base=id_recente)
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
    
    def _descobrir_id_mais_recente(self, id_base_inicial: int = 51216, range_busca: int = 100) -> int:
        """
        Descobre o ID mais recente do DOE/AL testando IDs altos primeiro.
        
        Args:
            id_base_inicial: ID inicial para começar a busca (padrão: ID de hoje conhecido)
            range_busca: Quantidade de IDs para testar para frente
            
        Returns:
            ID mais recente encontrado (o maior ID válido), ou id_base_inicial se não encontrar nenhum
        """
        logger.info(f"Descobrindo ID mais recente a partir de {id_base_inicial}...")
        
        # Testar IDs para frente (mais recentes primeiro)
        # Continuar até encontrar o ID mais alto válido
        id_mais_recente = id_base_inicial
        
        # Primeiro verificar se o ID base existe
        url_base = f"{self.api_base_url}/editions/downloadPdf/{id_base_inicial}"
        try:
            response = requests.head(url_base, timeout=3, verify=False)
            if response.status_code == 200:
                id_mais_recente = id_base_inicial
        except Exception:
            pass
        
        # Testar IDs para frente para encontrar o mais recente possível
        for offset in range(1, range_busca + 1):
            id_teste = id_base_inicial + offset
            url = f"{self.api_base_url}/editions/downloadPdf/{id_teste}"
            
            try:
                response = requests.head(url, timeout=3, verify=False)
                if response.status_code == 200:
                    id_mais_recente = id_teste  # Atualizar sempre que encontrar um mais recente
            except Exception:
                continue
        
        logger.info(f"ID mais recente descoberto: {id_mais_recente}")
        return id_mais_recente
    
    def _descobrir_ids_por_teste_sequencial(self, id_base: int = 51216, range_teste: int = 50) -> List[int]:
        """
        Descobre IDs de edições testando sequencialmente quando o endpoint de listagem não está disponível.
        Prioriza IDs recentes primeiro.
        
        Args:
            id_base: ID base conhecido para começar os testes (deve ser um ID recente)
            range_teste: Quantidade de IDs para testar para frente (recentes)
            
        Returns:
            Lista de IDs encontrados, ordenados do mais recente para o mais antigo
        """
        ids_recentes = []
        ids_antigos = []
        
        logger.info(f"Testando IDs sequenciais a partir de {id_base} (focando em IDs recentes)...")
        
        # Primeiro: testar o ID base
        url_base = f"{self.api_base_url}/editions/downloadPdf/{id_base}"
        try:
            response = requests.head(url_base, timeout=3, verify=False)
            if response.status_code == 200:
                logger.info(f"✅ ID base encontrado: {id_base}")
                ids_recentes.append(id_base)
        except Exception:
            pass
        
        # Segundo: testar IDs para frente (mais recentes) - prioridade máxima
        for offset in range(1, range_teste + 1):
            id_teste = id_base + offset
            url = f"{self.api_base_url}/editions/downloadPdf/{id_teste}"
            
            try:
                response = requests.head(url, timeout=3, verify=False)
                if response.status_code == 200:
                    logger.info(f"✅ ID recente encontrado: {id_teste}")
                    ids_recentes.append(id_teste)
            except Exception:
                continue
        
        # Terceiro: testar alguns IDs para trás (apenas os mais próximos, para pegar edições do mesmo dia)
        # Limitar a apenas 10 IDs para trás para não pegar IDs muito antigos
        for offset in range(1, 11):
            id_teste = id_base - offset
            if id_teste <= 0:
                break
                
            url = f"{self.api_base_url}/editions/downloadPdf/{id_teste}"
            
            try:
                response = requests.head(url, timeout=3, verify=False)
                if response.status_code == 200:
                    logger.info(f"✅ ID próximo encontrado: {id_teste}")
                    ids_antigos.append(id_teste)
            except Exception:
                continue
        
        # Combinar: IDs recentes primeiro, depois IDs antigos (ordenados decrescentemente)
        ids_antigos.sort(reverse=True)  # Mais recente primeiro dentro dos antigos
        ids_encontrados = sorted(set(ids_recentes), reverse=True) + ids_antigos
        
        if ids_encontrados:
            logger.info(f"Encontrados {len(ids_encontrados)} ID(s) através de teste sequencial (recentes primeiro): {ids_encontrados[:10]}...")
        else:
            logger.warning(f"Nenhum ID encontrado através de teste sequencial.")
        
        return ids_encontrados
    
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
            
            response = requests.get(url, timeout=60, stream=True, verify=False)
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
    
    def calcular_hash_sha256(self, caminho_arquivo: Path) -> str:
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
    
    def baixar_pdf(self, data: Optional[datetime] = None) -> Optional[Tuple[str, str]]:
        """
        Baixa o(s) PDF(s) do diário oficial para uma data específica
        
        Este método:
        1. Lista todas as edições disponíveis para a data
        2. Baixa todas as edições encontradas
        3. Retorna a primeira edição (normal) para manter compatibilidade
        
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
                    nome_arquivo = f"doe-al_{data_date.strftime('%Y-%m-%d')}_id{edition_id}.pdf"
                
                caminho_arquivo = self.diretorio_pdfs / nome_arquivo
                
                # Verificar se já existe (evitar re-download)
                if caminho_arquivo.exists():
                    logger.info(f"PDF já existe: {caminho_arquivo}")
                    hash_existente = self.calcular_hash_sha256(caminho_arquivo)
                    caminhos_baixados.append((str(caminho_arquivo), hash_existente))
                    continue
                
                # Salvar PDF
                with open(caminho_arquivo, 'wb') as f:
                    f.write(conteudo_pdf)
                
                # Calcular hash SHA-256
                hash_sha256 = self.calcular_hash_sha256(caminho_arquivo)
                
                logger.info(f"PDF salvo: {caminho_arquivo} (Hash: {hash_sha256[:16]}...)")
                caminhos_baixados.append((str(caminho_arquivo), hash_sha256))
            
            if not caminhos_baixados:
                logger.error(f"Nenhum PDF foi baixado com sucesso para {data_date}")
                return None
            
            # 3. Retornar primeira edição (normal) para compatibilidade
            caminho_primeiro, hash_primeiro = caminhos_baixados[0]
            
            if len(caminhos_baixados) > 1:
                logger.info(f"Múltiplas edições baixadas ({len(caminhos_baixados)}). "
                          f"Processando a primeira: {caminho_primeiro}")
                logger.info(f"Outras edições disponíveis: {[c[0] for c in caminhos_baixados[1:]]}")
            
            return caminho_primeiro, hash_primeiro
            
        except Exception as e:
            logger.error(f"Erro inesperado ao baixar PDF: {e}", exc_info=True)
            return None

