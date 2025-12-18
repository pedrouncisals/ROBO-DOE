"""
Pipeline principal de execução do sistema
"""

import logging
import yaml
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from ..coleta.doe_al import ColetorDOEAL
from ..extracao.pdf_parser import PDFParser
from ..processamento.normalizacao import NormalizadorTexto
from ..processamento.filtro import FiltroPalavrasChave
from ..classificacao.classificador import ClassificadorAtos
from ..persistencia.database import DatabaseManager
from ..persistencia.repositorio import RepositorioAtos

# Carregar variáveis de ambiente
load_dotenv()

logger = logging.getLogger(__name__)


class PipelineExecutor:
    """Executor do pipeline completo de processamento"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Inicializa o executor do pipeline
        
        Args:
            config_path: Caminho do arquivo de configuração YAML
        """
        # Carregar configurações
        if config_path is None:
            config_path = "config/config.yaml"
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Inicializar componentes
        self._inicializar_componentes()
    
    def _inicializar_componentes(self):
        """Inicializa todos os componentes do pipeline"""
        # Configurações de diretórios
        data_dir = os.getenv("DATA_DIR", "./data")
        pdfs_dir = os.getenv("PDFS_DIR", f"{data_dir}/pdfs")
        logs_dir = os.getenv("LOGS_DIR", f"{data_dir}/logs")
        
        Path(pdfs_dir).mkdir(parents=True, exist_ok=True)
        Path(logs_dir).mkdir(parents=True, exist_ok=True)
        
        # Coletor
        base_url = os.getenv("DOE_AL_BASE_URL", self.config.get("doe_al_base_url", "https://www.imprensaoficial.al.gov.br"))
        self.coletor = ColetorDOEAL(base_url, pdfs_dir)
        
        # Parser de PDF
        forcar_ocr = self.config.get("extracao", {}).get("forcar_ocr", False)
        self.parser = PDFParser(forcar_ocr=forcar_ocr)
        
        # Normalizador
        self.normalizador = NormalizadorTexto()
        
        # Filtro
        palavras_chave = self.config.get("palavras_chave", [])
        self.filtro = FiltroPalavrasChave(palavras_chave)
        
        # Classificador
        provider = os.getenv("LLM_PROVIDER", "openai")
        model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        temperatura = self.config.get("llm", {}).get("temperatura", 0.1)
        
        # Obter chave de API
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
        elif provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
        else:
            api_key = None
        
        if not api_key:
            logger.warning(f"Chave de API não encontrada para provider {provider}")
        
        self.classificador = ClassificadorAtos(
            provider=provider,
            model=model,
            api_key=api_key,
            temperatura=temperatura
        )
        
        # Banco de dados
        self.db_manager = DatabaseManager()
        if not self.db_manager.verificar_conexao():
            raise ConnectionError("Não foi possível conectar ao banco de dados")
        
        # Categorias
        self.categorias = self.config.get("categorias", [])
    
    def executar(self, data: Optional[datetime] = None) -> bool:
        """
        Executa o pipeline completo para uma data específica
        
        Args:
            data: Data do diário (padrão: hoje)
            
        Returns:
            True se executado com sucesso, False caso contrário
        """
        if data is None:
            data = datetime.now()
        
        logger.info(f"Iniciando pipeline para data: {data.strftime('%Y-%m-%d')}")
        
        try:
            # 1. Coleta do PDF
            logger.info("Etapa 1: Coleta do PDF")
            resultado_coleta = self.coletor.baixar_pdf(data)
            
            if not resultado_coleta:
                logger.error("Falha na coleta do PDF")
                return False
            
            caminho_pdf, hash_pdf = resultado_coleta
            
            # Verificar se já foi processado
            sessao = self.db_manager.obter_sessao()
            repositorio = RepositorioAtos(sessao)
            
            documento_existente = repositorio.verificar_documento_existente(hash_pdf)
            if documento_existente:
                logger.info(f"Documento já processado anteriormente: {documento_existente.id}")
                sessao.close()
                return True
            
            # 2. Extração de texto
            logger.info("Etapa 2: Extração de texto")
            texto_bruto = self.parser.extrair_texto(caminho_pdf)
            
            if not texto_bruto:
                logger.error("Falha na extração de texto")
                sessao.close()
                return False
            
            logger.info(f"Texto extraído: {len(texto_bruto)} caracteres")
            
            # 3. Normalização
            logger.info("Etapa 3: Normalização de texto")
            texto_normalizado = self.normalizador.normalizar(texto_bruto)
            logger.info(f"Texto normalizado: {len(texto_normalizado)} caracteres")
            
            # 4. Filtro por palavras-chave
            logger.info("Etapa 4: Filtro por palavras-chave")
            tamanho_minimo = self.config.get("extracao", {}).get("tamanho_minimo_trecho", 50)
            trechos_filtrados = self.filtro.filtrar_trechos(texto_normalizado, tamanho_minimo)
            
            if not trechos_filtrados:
                logger.info("Nenhum trecho encontrado com palavras-chave")
                # Criar documento mesmo sem atos (para registro)
                documento = repositorio.criar_documento(
                    data.date(),
                    caminho_pdf,
                    hash_pdf
                )
                repositorio.commit()
                sessao.close()
                return True
            
            logger.info(f"Trechos encontrados: {len(trechos_filtrados)}")
            
            # 5. Criar documento no banco
            documento = repositorio.criar_documento(
                data.date(),
                caminho_pdf,
                hash_pdf
            )
            
            # 6. Classificação e extração
            logger.info("Etapa 5: Classificação e extração")
            tamanho_maximo = self.config.get("extracao", {}).get("tamanho_maximo_trecho", 5000)
            atos_processados = 0
            
            for trecho, palavra_chave in trechos_filtrados:
                # Dividir trecho se muito grande
                trechos_divididos = self.normalizador.dividir_em_trechos(trecho, tamanho_maximo)
                
                for trecho_dividido in trechos_divididos:
                    # Classificar
                    resultado_classificacao = self.classificador.classificar(
                        trecho_dividido,
                        self.categorias
                    )
                    
                    if resultado_classificacao:
                        # Adicionar trecho original
                        resultado_classificacao['trecho_original'] = trecho_dividido[:1000]  # Limitar tamanho
                        
                        # Criar ato
                        repositorio.criar_ato(documento.id, resultado_classificacao)
                        atos_processados += 1
            
            # 7. Persistência
            logger.info("Etapa 6: Persistência")
            repositorio.commit()
            sessao.close()
            
            logger.info(f"Pipeline concluído com sucesso: {atos_processados} ato(s) processado(s)")
            return True
            
        except Exception as e:
            logger.error(f"Erro no pipeline: {e}", exc_info=True)
            if 'sessao' in locals():
                repositorio.rollback()
                sessao.close()
            return False

