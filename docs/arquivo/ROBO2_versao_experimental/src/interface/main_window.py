"""
Janela principal da aplicação desktop
"""

import sys
import logging
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
    QDateEdit, QComboBox, QTextEdit, QMessageBox, QFileDialog,
    QTabWidget, QHeaderView, QSplitter
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

# Tentar usar PostgreSQL primeiro, se falhar usa SQLite
try:
    from ..persistencia.database import DatabaseManager
    USE_SQLITE = False
except:
    from ..persistencia.database_sqlite import DatabaseManager
    USE_SQLITE = True

from ..persistencia.repositorio import RepositorioAtos

# Importar Ato do módulo correto
if USE_SQLITE:
    from ..persistencia.database_sqlite import Ato
else:
    from ..persistencia.database import Ato

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Janela principal da aplicação"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = None
        self.repositorio = None
        self.init_ui()
        self.connect_database()
        
    def init_ui(self):
        """Inicializa a interface"""
        self.setWindowTitle("DOE-AL UNCISAL - Sistema de Análise")
        self.setGeometry(100, 100, 1400, 900)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        
        # Barra de título
        title_layout = QHBoxLayout()
        title_label = QLabel("📋 Sistema de Análise do DOE-AL - UNCISAL")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # Botão atualizar
        self.btn_atualizar = QPushButton("🔄 Atualizar")
        self.btn_atualizar.clicked.connect(self.carregar_atos)
        title_layout.addWidget(self.btn_atualizar)
        
        main_layout.addLayout(title_layout)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Lista de Atos
        self.tab_atos = self.criar_tab_atos()
        self.tabs.addTab(self.tab_atos, "📄 Atos")
        
        # Tab 2: Estatísticas
        self.tab_stats = self.criar_tab_estatisticas()
        self.tabs.addTab(self.tab_stats, "📊 Estatísticas")
        
        # Tab 3: Busca
        self.tab_busca = self.criar_tab_busca()
        self.tabs.addTab(self.tab_busca, "🔍 Busca")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.statusBar().showMessage("Pronto")
        
    def criar_tab_atos(self) -> QWidget:
        """Cria a tab de listagem de atos"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Filtros
        filtros_layout = QHBoxLayout()
        
        # Filtro por data
        filtros_layout.addWidget(QLabel("Data início:"))
        self.date_inicio = QDateEdit()
        self.date_inicio.setDate(QDate.currentDate().addDays(-30))
        self.date_inicio.setCalendarPopup(True)
        filtros_layout.addWidget(self.date_inicio)
        
        filtros_layout.addWidget(QLabel("Data fim:"))
        self.date_fim = QDateEdit()
        self.date_fim.setDate(QDate.currentDate())
        self.date_fim.setCalendarPopup(True)
        filtros_layout.addWidget(self.date_fim)
        
        # Filtro por tipo
        filtros_layout.addWidget(QLabel("Tipo:"))
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItem("Todos")
        self.combo_tipo.addItems([
            "Nomeação", "Exoneração", "Designação", "Lei", 
            "Decreto", "Portaria", "Edital", 
            "Reajuste / Subsídio / Remuneração", "Outros"
        ])
        filtros_layout.addWidget(self.combo_tipo)
        
        # Botão filtrar
        btn_filtrar = QPushButton("🔍 Filtrar")
        btn_filtrar.clicked.connect(self.carregar_atos)
        filtros_layout.addWidget(btn_filtrar)
        
        # Botão exportar
        btn_exportar = QPushButton("📥 Exportar CSV")
        btn_exportar.clicked.connect(self.exportar_csv)
        filtros_layout.addWidget(btn_exportar)
        
        filtros_layout.addStretch()
        layout.addLayout(filtros_layout)
        
        # Tabela de atos
        self.tabela_atos = QTableWidget()
        self.tabela_atos.setColumnCount(6)
        self.tabela_atos.setHorizontalHeaderLabels([
            "ID", "Data", "Tipo", "Número", "Resumo", "Pessoas"
        ])
        self.tabela_atos.horizontalHeader().setStretchLastSection(True)
        self.tabela_atos.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela_atos.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela_atos.doubleClicked.connect(self.ver_detalhes_ato)
        
        layout.addWidget(self.tabela_atos)
        
        return widget
    
    def criar_tab_estatisticas(self) -> QWidget:
        """Cria a tab de estatísticas"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Botão atualizar stats
        btn_atualizar = QPushButton("🔄 Atualizar Estatísticas")
        btn_atualizar.clicked.connect(self.carregar_estatisticas)
        layout.addWidget(btn_atualizar)
        
        # Área de texto para estatísticas
        self.texto_stats = QTextEdit()
        self.texto_stats.setReadOnly(True)
        layout.addWidget(self.texto_stats)
        
        return widget
    
    def criar_tab_busca(self) -> QWidget:
        """Cria a tab de busca"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Campo de busca
        busca_layout = QHBoxLayout()
        busca_layout.addWidget(QLabel("Buscar:"))
        self.campo_busca = QLineEdit()
        self.campo_busca.setPlaceholderText("Digite texto para buscar...")
        self.campo_busca.returnPressed.connect(self.buscar_texto)
        busca_layout.addWidget(self.campo_busca)
        
        btn_buscar = QPushButton("🔍 Buscar")
        btn_buscar.clicked.connect(self.buscar_texto)
        busca_layout.addWidget(btn_buscar)
        
        layout.addLayout(busca_layout)
        
        # Resultados
        self.resultados_busca = QTextEdit()
        self.resultados_busca.setReadOnly(True)
        layout.addWidget(self.resultados_busca)
        
        return widget
    
    def connect_database(self):
        """Conecta ao banco de dados"""
        try:
            self.db_manager = DatabaseManager()
            
            # Criar tabelas se não existirem
            try:
                self.db_manager.criar_tabelas()
            except:
                pass  # Tabelas já existem
            
            if not self.db_manager.verificar_conexao():
                QMessageBox.critical(
                    self, "Erro", 
                    "Não foi possível conectar ao banco de dados.\n"
                    "Verifique as configurações no arquivo .env"
                )
                return
            
            sessao = self.db_manager.obter_sessao()
            self.repositorio = RepositorioAtos(sessao)
            
            db_type = "SQLite" if USE_SQLITE else "PostgreSQL"
            self.statusBar().showMessage(f"Conectado ao banco de dados ({db_type})")
            self.carregar_atos()
            
        except Exception as e:
            logger.error(f"Erro ao conectar banco: {e}", exc_info=True)
            QMessageBox.critical(
                self, "Erro", 
                f"Erro ao conectar ao banco de dados:\n{str(e)}"
            )
    
    def carregar_atos(self):
        """Carrega atos na tabela"""
        if not self.repositorio:
            return
        
        try:
            # Obter filtros
            data_inicio = self.date_inicio.date().toPyDate()
            data_fim = self.date_fim.date().toPyDate()
            tipo_ato = None if self.combo_tipo.currentText() == "Todos" else self.combo_tipo.currentText()
            
            # Buscar atos
            atos = self.repositorio.listar_atos(
                data_inicio=data_inicio,
                data_fim=data_fim,
                tipo_ato=tipo_ato,
                limite=1000
            )
            
            # Preencher tabela
            self.tabela_atos.setRowCount(len(atos))
            
            for row, ato in enumerate(atos):
                self.tabela_atos.setItem(row, 0, QTableWidgetItem(str(ato.id)))
                self.tabela_atos.setItem(row, 1, QTableWidgetItem(
                    ato.data_publicacao.strftime("%d/%m/%Y") if ato.data_publicacao else ""
                ))
                self.tabela_atos.setItem(row, 2, QTableWidgetItem(ato.tipo_ato))
                self.tabela_atos.setItem(row, 3, QTableWidgetItem(ato.numero_ato or ""))
                self.tabela_atos.setItem(row, 4, QTableWidgetItem(
                    (ato.resumo or "")[:100] + "..." if ato.resumo and len(ato.resumo) > 100 else (ato.resumo or "")
                ))
                
                # Pessoas
                pessoas_str = ", ".join([p.nome for p in ato.pessoas]) if ato.pessoas else ""
                self.tabela_atos.setItem(row, 5, QTableWidgetItem(pessoas_str))
            
            self.statusBar().showMessage(f"Carregados {len(atos)} ato(s)")
            
        except Exception as e:
            logger.error(f"Erro ao carregar atos: {e}", exc_info=True)
            QMessageBox.critical(self, "Erro", f"Erro ao carregar atos:\n{str(e)}")
    
    def ver_detalhes_ato(self, index):
        """Exibe detalhes do ato selecionado"""
        row = index.row()
        ato_id = int(self.tabela_atos.item(row, 0).text())
        
        try:
            sessao = self.db_manager.obter_sessao()
            ato = sessao.query(Ato).filter(Ato.id == ato_id).first()
            
            if not ato:
                QMessageBox.warning(self, "Aviso", "Ato não encontrado")
                return
            
            # Criar janela de detalhes
            dialog = QMessageBox(self)
            dialog.setWindowTitle(f"Detalhes do Ato #{ato.id}")
            
            detalhes = f"""
<b>Tipo:</b> {ato.tipo_ato}<br>
<b>Número:</b> {ato.numero_ato or 'N/A'}<br>
<b>Data Publicação:</b> {ato.data_publicacao.strftime('%d/%m/%Y') if ato.data_publicacao else 'N/A'}<br>
<b>Data Processamento:</b> {ato.data_processamento.strftime('%d/%m/%Y')}<br>
<br>
<b>Resumo:</b><br>
{ato.resumo or 'N/A'}<br>
<br>
<b>Pessoas:</b><br>
{', '.join([p.nome for p in ato.pessoas]) if ato.pessoas else 'Nenhuma'}<br>
<br>
<b>Trecho Original:</b><br>
{ato.trecho_original[:500] + '...' if len(ato.trecho_original) > 500 else ato.trecho_original}
"""
            
            dialog.setText(detalhes)
            dialog.setTextFormat(Qt.RichText)
            dialog.exec_()
            
            sessao.close()
            
        except Exception as e:
            logger.error(f"Erro ao exibir detalhes: {e}", exc_info=True)
            QMessageBox.critical(self, "Erro", f"Erro ao exibir detalhes:\n{str(e)}")
    
    def carregar_estatisticas(self):
        """Carrega estatísticas"""
        if not self.repositorio:
            return
        
        try:
            contagem = self.repositorio.contar_atos_por_tipo()
            total = sum(contagem.values())
            
            stats_text = f"""
<h2>Estatísticas do Sistema</h2>
<p><b>Total de Atos:</b> {total}</p>
<h3>Atos por Tipo:</h3>
<ul>
"""
            for tipo, count in sorted(contagem.items(), key=lambda x: x[1], reverse=True):
                porcentagem = (count / total * 100) if total > 0 else 0
                stats_text += f"<li><b>{tipo}:</b> {count} ({porcentagem:.1f}%)</li>\n"
            
            stats_text += "</ul>"
            
            self.texto_stats.setHtml(stats_text)
            self.statusBar().showMessage("Estatísticas atualizadas")
            
        except Exception as e:
            logger.error(f"Erro ao carregar estatísticas: {e}", exc_info=True)
            QMessageBox.critical(self, "Erro", f"Erro ao carregar estatísticas:\n{str(e)}")
    
    def buscar_texto(self):
        """Busca texto nos atos"""
        texto = self.campo_busca.text().strip()
        
        if not texto:
            QMessageBox.warning(self, "Aviso", "Digite um texto para buscar")
            return
        
        if not self.repositorio:
            return
        
        try:
            # Buscar atos que contenham o texto
            sessao = self.db_manager.obter_sessao()
            from sqlalchemy import or_
            
            atos = sessao.query(Ato).filter(
                or_(
                    Ato.resumo.ilike(f"%{texto}%"),
                    Ato.trecho_original.ilike(f"%{texto}%"),
                    Ato.numero_ato.ilike(f"%{texto}%")
                )
            ).limit(50).all()
            
            if not atos:
                self.resultados_busca.setText(f"Nenhum resultado encontrado para: '{texto}'")
                return
            
            resultados_text = f"<h2>Resultados para: '{texto}'</h2><p>Encontrados: {len(atos)} ato(s)</p><hr>"
            
            for ato in atos:
                resultados_text += f"""
<h3>Ato #{ato.id} - {ato.tipo_ato}</h3>
<p><b>Data:</b> {ato.data_publicacao.strftime('%d/%m/%Y') if ato.data_publicacao else 'N/A'}</p>
<p><b>Resumo:</b> {ato.resumo or 'N/A'}</p>
<hr>
"""
            
            self.resultados_busca.setHtml(resultados_text)
            sessao.close()
            
        except Exception as e:
            logger.error(f"Erro na busca: {e}", exc_info=True)
            QMessageBox.critical(self, "Erro", f"Erro na busca:\n{str(e)}")
    
    def exportar_csv(self):
        """Exporta atos para CSV"""
        if not self.repositorio:
            return
        
        try:
            arquivo, _ = QFileDialog.getSaveFileName(
                self, "Exportar CSV", "", "CSV Files (*.csv)"
            )
            
            if not arquivo:
                return
            
            # Obter atos
            data_inicio = self.date_inicio.date().toPyDate()
            data_fim = self.date_fim.date().toPyDate()
            tipo_ato = None if self.combo_tipo.currentText() == "Todos" else self.combo_tipo.currentText()
            
            atos = self.repositorio.listar_atos(
                data_inicio=data_inicio,
                data_fim=data_fim,
                tipo_ato=tipo_ato,
                limite=10000
            )
            
            # Escrever CSV
            import csv
            with open(arquivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'ID', 'Data', 'Tipo', 'Número', 'Resumo', 'Pessoas'
                ])
                
                for ato in atos:
                    pessoas_str = ", ".join([p.nome for p in ato.pessoas]) if ato.pessoas else ""
                    writer.writerow([
                        ato.id,
                        ato.data_publicacao.strftime('%d/%m/%Y') if ato.data_publicacao else '',
                        ato.tipo_ato,
                        ato.numero_ato or '',
                        ato.resumo or '',
                        pessoas_str
                    ])
            
            QMessageBox.information(
                self, "Sucesso", 
                f"Exportados {len(atos)} ato(s) para {arquivo}"
            )
            
        except Exception as e:
            logger.error(f"Erro ao exportar: {e}", exc_info=True)
            QMessageBox.critical(self, "Erro", f"Erro ao exportar:\n{str(e)}")
    
    def closeEvent(self, event):
        """Evento de fechamento"""
        if self.db_manager and hasattr(self.repositorio, 'sessao'):
            if self.repositorio.sessao:
                self.repositorio.sessao.close()
        event.accept()


def main():
    """Função principal para executar a aplicação"""
    app = QApplication(sys.argv)
    
    # Estilo moderno
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

