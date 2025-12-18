"""
Modelos de banco de dados e conexão
"""

import logging
import os
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, Date, Text, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)

Base = declarative_base()

# Tabela de relacionamento muitos-para-muitos
atos_pessoas = Table(
    'atos_pessoas',
    Base.metadata,
    Column('ato_id', Integer, ForeignKey('atos.id'), primary_key=True),
    Column('pessoa_id', Integer, ForeignKey('pessoas.id'), primary_key=True),
    Column('cargo', String(500))
)


class Documento(Base):
    """Modelo para documentos (PDFs) coletados"""
    __tablename__ = 'documentos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    data_publicacao = Column(Date, nullable=False, index=True)
    caminho_pdf = Column(String(1000), nullable=False, unique=True)
    hash_pdf = Column(String(64), nullable=False, unique=True, index=True)
    data_coleta = Column(Date, default=datetime.now, nullable=False)
    
    # Relacionamento com atos
    atos = relationship("Ato", back_populates="documento", cascade="all, delete-orphan")


class Ato(Base):
    """Modelo para atos administrativos extraídos"""
    __tablename__ = 'atos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    documento_id = Column(Integer, ForeignKey('documentos.id'), nullable=False, index=True)
    tipo_ato = Column(String(100), nullable=False, index=True)
    numero_ato = Column(String(200))
    resumo = Column(Text)
    trecho_original = Column(Text, nullable=False)
    data_publicacao = Column(Date, index=True)
    data_processamento = Column(Date, default=datetime.now, nullable=False)
    
    # Relacionamentos
    documento = relationship("Documento", back_populates="atos")
    pessoas = relationship("Pessoa", secondary=atos_pessoas, back_populates="atos")


class Pessoa(Base):
    """Modelo para pessoas mencionadas nos atos"""
    __tablename__ = 'pessoas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(500), nullable=False, index=True)
    
    # Relacionamentos
    atos = relationship("Ato", secondary=atos_pessoas, back_populates="pessoas")


class DatabaseManager:
    """Gerenciador de conexão com banco de dados"""
    
    def __init__(self, db_url: Optional[str] = None):
        """
        Inicializa o gerenciador de banco de dados
        
        Args:
            db_url: URL de conexão do banco (se None, constrói das variáveis de ambiente)
        """
        if db_url is None:
            db_url = self._construir_url_banco()
        
        self.engine = create_engine(db_url, poolclass=NullPool, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def _construir_url_banco(self) -> str:
        """Constrói URL de conexão a partir de variáveis de ambiente"""
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "doe_al_uncisal")
        user = os.getenv("DB_USER", "postgres")
        password = os.getenv("DB_PASSWORD", "")
        
        return f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
    
    def criar_tabelas(self):
        """Cria todas as tabelas do banco de dados"""
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Tabelas criadas com sucesso")
        except Exception as e:
            logger.error(f"Erro ao criar tabelas: {e}", exc_info=True)
            raise
    
    def obter_sessao(self):
        """Obtém uma sessão do banco de dados"""
        return self.SessionLocal()
    
    def verificar_conexao(self) -> bool:
        """Verifica se a conexão com o banco está funcionando"""
        try:
            with self.engine.connect() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Erro ao verificar conexão: {e}")
            return False

