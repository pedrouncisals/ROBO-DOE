"""
Repositório para operações de persistência
"""

import logging
from datetime import datetime, date
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import and_

# Tentar importar do PostgreSQL primeiro, se falhar usa SQLite
try:
    from .database import Documento, Ato, Pessoa, atos_pessoas
except ImportError:
    from .database_sqlite import Documento, Ato, Pessoa, atos_pessoas

logger = logging.getLogger(__name__)


class RepositorioAtos:
    """Repositório para operações com atos administrativos"""
    
    def __init__(self, sessao: Session):
        """
        Inicializa o repositório
        
        Args:
            sessao: Sessão do banco de dados
        """
        self.sessao = sessao
    
    def verificar_documento_existente(self, hash_pdf: str) -> Optional[Documento]:
        """
        Verifica se documento já existe pelo hash
        
        Args:
            hash_pdf: Hash SHA-256 do PDF
            
        Returns:
            Documento se existir, None caso contrário
        """
        return self.sessao.query(Documento).filter(
            Documento.hash_pdf == hash_pdf
        ).first()
    
    def criar_documento(self, data_publicacao: date, caminho_pdf: str, 
                       hash_pdf: str) -> Documento:
        """
        Cria um novo documento
        
        Args:
            data_publicacao: Data de publicação do diário
            caminho_pdf: Caminho do arquivo PDF
            hash_pdf: Hash SHA-256 do PDF
            
        Returns:
            Documento criado
        """
        documento = Documento(
            data_publicacao=data_publicacao,
            caminho_pdf=caminho_pdf,
            hash_pdf=hash_pdf,
            data_coleta=datetime.now().date()
        )
        self.sessao.add(documento)
        self.sessao.flush()
        logger.info(f"Documento criado: ID {documento.id}, data {data_publicacao}")
        return documento
    
    def criar_ato(self, documento_id: int, dados_ato: Dict) -> Ato:
        """
        Cria um novo ato administrativo
        
        Args:
            documento_id: ID do documento relacionado
            dados_ato: Dicionário com dados do ato
            
        Returns:
            Ato criado
        """
        # Converter data_publicacao se for string
        data_pub = dados_ato.get('data_publicacao')
        if isinstance(data_pub, str):
            try:
                data_pub = datetime.strptime(data_pub, '%Y-%m-%d').date()
            except:
                data_pub = None
        
        ato = Ato(
            documento_id=documento_id,
            tipo_ato=dados_ato.get('tipo_ato', 'Outros'),
            numero_ato=dados_ato.get('numero_ato'),
            resumo=dados_ato.get('resumo'),
            trecho_original=dados_ato.get('trecho_original', ''),
            data_publicacao=data_pub,
            data_processamento=datetime.now().date()
        )
        
        self.sessao.add(ato)
        self.sessao.flush()
        
        # Processar pessoas mencionadas
        nome_pessoa = dados_ato.get('nome_pessoa')
        cargo = dados_ato.get('cargo')
        
        if nome_pessoa:
            pessoa = self._obter_ou_criar_pessoa(nome_pessoa)
            # Criar relacionamento
            self.sessao.execute(
                atos_pessoas.insert().values(
                    ato_id=ato.id,
                    pessoa_id=pessoa.id,
                    cargo=cargo
                )
            )
        
        logger.info(f"Ato criado: ID {ato.id}, tipo {ato.tipo_ato}")
        return ato
    
    def _obter_ou_criar_pessoa(self, nome: str) -> Pessoa:
        """
        Obtém pessoa existente ou cria nova
        
        Args:
            nome: Nome da pessoa
            
        Returns:
            Pessoa
        """
        pessoa = self.sessao.query(Pessoa).filter(
            Pessoa.nome.ilike(nome.strip())
        ).first()
        
        if not pessoa:
            pessoa = Pessoa(nome=nome.strip())
            self.sessao.add(pessoa)
            self.sessao.flush()
            logger.debug(f"Pessoa criada: {nome}")
        
        return pessoa
    
    def listar_atos(self, data_inicio: Optional[date] = None, 
                   data_fim: Optional[date] = None,
                   tipo_ato: Optional[str] = None,
                   limite: int = 100) -> List[Ato]:
        """
        Lista atos com filtros
        
        Args:
            data_inicio: Data inicial para filtrar
            data_fim: Data final para filtrar
            tipo_ato: Tipo de ato para filtrar
            limite: Limite de resultados
            
        Returns:
            Lista de atos
        """
        query = self.sessao.query(Ato)
        
        if data_inicio:
            query = query.filter(Ato.data_publicacao >= data_inicio)
        if data_fim:
            query = query.filter(Ato.data_publicacao <= data_fim)
        if tipo_ato:
            query = query.filter(Ato.tipo_ato == tipo_ato)
        
        return query.order_by(Ato.data_publicacao.desc()).limit(limite).all()
    
    def contar_atos_por_tipo(self) -> Dict[str, int]:
        """
        Conta atos por tipo
        
        Returns:
            Dicionário com contagem por tipo
        """
        from sqlalchemy import func
        resultados = self.sessao.query(
            Ato.tipo_ato,
            func.count(Ato.id).label('count')
        ).group_by(Ato.tipo_ato).all()
        
        return {tipo: count for tipo, count in resultados}
    
    def commit(self):
        """Confirma transação"""
        try:
            self.sessao.commit()
            logger.debug("Transação confirmada")
        except Exception as e:
            self.sessao.rollback()
            logger.error(f"Erro ao confirmar transação: {e}", exc_info=True)
            raise
    
    def rollback(self):
        """Reverte transação"""
        self.sessao.rollback()
        logger.debug("Transação revertida")

