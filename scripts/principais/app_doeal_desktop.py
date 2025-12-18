# -*- coding: utf-8 -*-
"""
Aplicativo Desktop para Monitoramento DOE/AL
Interface gráfica simples para executar monitoramento e mostrar relatório.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import subprocess
import sys
import os
from datetime import datetime, timedelta, date
from pathlib import Path
import json
import calendar
import logging

# Adicionar caminho para módulos melhorados
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Importar novos módulos melhorados
try:
    from coleta.api_doeal import ColetorDOEAL
    from processamento.normalizacao import NormalizadorTexto
    from processamento.filtro import FiltroPalavrasChave
    from utils.validacao import calcular_hash_sha256, validar_pdf
    from extracao.pdf_parser import PDFParser
    MELHORIAS_DISPONIVEIS = True
except ImportError as e:
    MELHORIAS_DISPONIVEIS = False
    logging.warning(f"Módulos melhorados não disponíveis: {e}")

# Importar módulos opcionais (Fase 2)
try:
    from classificacao.classificador import ClassificadorAtos
    CLASSIFICACAO_DISPONIVEL = True
except ImportError:
    CLASSIFICACAO_DISPONIVEL = False

class DOEALMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔍 Monitor DOE/AL - UNCISAL (Versão Melhorada)")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Inicializar componentes melhorados (se disponíveis)
        self.coletor = None
        self.normalizador = None
        self.filtro = None
        self.parser_pdf = None
        self.classificador_llm = None
        
        if MELHORIAS_DISPONIVEIS:
            try:
                self.coletor = ColetorDOEAL(diretorio_pdfs="pdfs_doeal")
                self.normalizador = NormalizadorTexto()
                self.filtro = FiltroPalavrasChave(['UNCISAL', 'Nomear', 'nomeação', 'PORTARIA'])
                self.parser_pdf = PDFParser(forcar_ocr=False)
                
                # Inicializar classificador LLM (opcional)
                if CLASSIFICACAO_DISPONIVEL:
                    try:
                        import os
                        provider = os.getenv("LLM_PROVIDER", "openai")
                        model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
                        if os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"):
                            self.classificador_llm = ClassificadorAtos(provider=provider, model=model)
                    except:
                        pass
            except Exception as e:
                logging.warning(f"Erro ao inicializar módulos melhorados: {e}")
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configura a interface do usuário."""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="🔍 Monitor DOE/AL - UNCISAL", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Frame de opções de data
        date_frame = ttk.LabelFrame(main_frame, text="📅 Opções de Data", padding="10")
        date_frame.grid(row=1, column=0, columnspan=2, pady=(0, 20), sticky=(tk.W, tk.E))
        
        # Variáveis de data
        self.data_inicio = tk.StringVar()
        self.data_fim = tk.StringVar()
        self.periodo_var = tk.StringVar(value="hoje")
        self.modo_rapido = tk.BooleanVar(value=True)  # Modo rápido por padrão
        
        # Definir datas padrão
        hoje = datetime.now()
        self.data_inicio.set(hoje.strftime("%Y-%m-%d"))
        self.data_fim.set(hoje.strftime("%Y-%m-%d"))
        
        # Opções de período
        periodo_frame = ttk.Frame(date_frame)
        periodo_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        ttk.Label(periodo_frame, text="Período:").grid(row=0, column=0, padx=(0, 10))
        
        periodos = [
            ("Hoje", "hoje"),
            ("Últimos 7 dias", "semana"),
            ("Últimos 30 dias", "mes"),
            ("Esta semana", "semana_atual"),
            ("Este mês", "mes_atual"),
            ("Personalizado", "personalizado")
        ]
        
        for i, (texto, valor) in enumerate(periodos):
            ttk.Radiobutton(periodo_frame, text=texto, variable=self.periodo_var, 
                           value=valor, command=self.atualizar_datas).grid(row=0, column=i+1, padx=(0, 10))
        
        # Datas personalizadas
        date_input_frame = ttk.Frame(date_frame)
        date_input_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        ttk.Label(date_input_frame, text="De:").grid(row=0, column=0, padx=(0, 5))
        self.entry_inicio = ttk.Entry(date_input_frame, textvariable=self.data_inicio, width=12)
        self.entry_inicio.grid(row=0, column=1, padx=(0, 20))
        
        ttk.Label(date_input_frame, text="Até:").grid(row=0, column=2, padx=(0, 5))
        self.entry_fim = ttk.Entry(date_input_frame, textvariable=self.data_fim, width=12)
        self.entry_fim.grid(row=0, column=3, padx=(0, 20))
        
        # Botão para aplicar período
        ttk.Button(date_input_frame, text="Aplicar", 
                  command=self.aplicar_periodo).grid(row=0, column=4)
        
        # Checkbox para modo rápido
        ttk.Checkbutton(date_input_frame, text="Modo Rápido (10 IDs)", 
                       variable=self.modo_rapido).grid(row=0, column=5, padx=(20, 0))
        
        # Frame de botões
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 20))
        
        # Botão Monitorar
        texto_botao = "🔍 Monitorar DOE/AL"
        if MELHORIAS_DISPONIVEIS:
            texto_botao += " (Melhorado)"
        self.monitor_button = ttk.Button(button_frame, text=texto_botao, 
                                        command=self.monitor_doeal, style='Accent.TButton')
        self.monitor_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botão Testar IDs
        self.test_button = ttk.Button(button_frame, text="🧪 Testar IDs Futuros", 
                                     command=self.test_ids_futuros)
        self.test_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botão Analisar Período
        self.periodo_button = ttk.Button(button_frame, text="📊 Analisar Período", 
                                        command=self.analisar_periodo)
        self.periodo_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botão Ver Histórico
        self.history_button = ttk.Button(button_frame, text="📋 Ver Histórico", 
                                        command=self.show_history)
        self.history_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botão Status Melhorias (novo)
        if MELHORIAS_DISPONIVEIS:
            self.status_button = ttk.Button(button_frame, text="ℹ️ Status Melhorias", 
                                           command=self.mostrar_status_melhorias)
            self.status_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botão Limpar
        self.clear_button = ttk.Button(button_frame, text="🗑️ Limpar", 
                                      command=self.clear_output)
        self.clear_button.pack(side=tk.LEFT)
        
        # Barra de progresso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Área de texto para output
        self.output_text = scrolledtext.ScrolledText(main_frame, height=20, width=80, 
                                                   font=('Consolas', 10))
        self.output_text.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto para monitorar")
        status_label = ttk.Label(main_frame, textvariable=self.status_var)
        status_label.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Aplicar período inicial
        self.atualizar_datas()
        
    def atualizar_datas(self):
        """Atualiza as datas baseado no período selecionado."""
        hoje = datetime.now()
        periodo = self.periodo_var.get()
        
        if periodo == "hoje":
            self.data_inicio.set(hoje.strftime("%Y-%m-%d"))
            self.data_fim.set(hoje.strftime("%Y-%m-%d"))
            
        elif periodo == "semana":
            inicio = hoje - timedelta(days=7)
            self.data_inicio.set(inicio.strftime("%Y-%m-%d"))
            self.data_fim.set(hoje.strftime("%Y-%m-%d"))
            
        elif periodo == "mes":
            inicio = hoje - timedelta(days=30)
            self.data_inicio.set(inicio.strftime("%Y-%m-%d"))
            self.data_fim.set(hoje.strftime("%Y-%m-%d"))
            
        elif periodo == "semana_atual":
            # Início da semana (segunda-feira)
            inicio_semana = hoje - timedelta(days=hoje.weekday())
            self.data_inicio.set(inicio_semana.strftime("%Y-%m-%d"))
            self.data_fim.set(hoje.strftime("%Y-%m-%d"))
            
        elif periodo == "mes_atual":
            # Início do mês
            inicio_mes = hoje.replace(day=1)
            self.data_inicio.set(inicio_mes.strftime("%Y-%m-%d"))
            self.data_fim.set(hoje.strftime("%Y-%m-%d"))
            
        # Para "personalizado", manter as datas atuais
        
    def aplicar_periodo(self):
        """Aplica o período selecionado."""
        self.atualizar_datas()
        self.log_message(f"📅 Período aplicado: {self.data_inicio.get()} até {self.data_fim.get()}")
        
    def log_message(self, message):
        """Adiciona mensagem ao output com timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.output_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.output_text.see(tk.END)
        self.root.update()
        
    def monitor_doeal(self):
        """Executa o monitoramento DOE/AL."""
        self.monitor_button.config(state='disabled')
        self.progress.start()
        self.status_var.set("Monitorando DOE/AL...")
        
        # Executar em thread separada
        thread = threading.Thread(target=self._run_monitor)
        thread.daemon = True
        thread.start()
        
    def _run_monitor(self):
        """Executa o monitoramento em thread separada."""
        try:
            self.log_message("🚀 Iniciando monitoramento DOE/AL...")
            
            # Verificar se há datas personalizadas selecionadas
            data_inicio = self.data_inicio.get()
            data_fim = self.data_fim.get()
            modo_rapido = self.modo_rapido.get()
            
            # Se as datas foram aplicadas, usar análise de período
            if data_inicio and data_fim:
                self.log_message(f"📅 Usando datas personalizadas: {data_inicio} até {data_fim}")
                self.log_message(f"Modo: {'RÁPIDO' if modo_rapido else 'COMPLETO'}")
                
                # Usar módulos melhorados se disponíveis
                if MELHORIAS_DISPONIVEIS and self.coletor:
                    self._monitorar_periodo_melhorado(data_inicio, data_fim, modo_rapido)
                else:
                    # Fallback para método antigo
                    script_analise = self.criar_script_analise_periodo(data_inicio, data_fim, modo_rapido)
                    if script_analise:
                        result = subprocess.run([sys.executable, script_analise], 
                                              capture_output=True, text=True, encoding='utf-8', errors='ignore')
                        if result.returncode == 0:
                            self.log_message("✅ Análise de período concluída!")
                            self.log_message(result.stdout)
                        else:
                            self.log_message(f"❌ Erro na análise: {result.stderr}")
                    else:
                        self.log_message("❌ Erro ao criar script de análise")
            else:
                # Monitoramento normal (DOE mais recente) - usar versão melhorada
                if MELHORIAS_DISPONIVEIS and self.coletor:
                    self._monitorar_hoje_melhorado()
                else:
                    # Fallback para método antigo
                    self.log_message("📥 Baixando PDF do DOE/AL mais recente...")
                    script_path = "scripts/principais/monitor_doeal_automatico_melhorado.py"
                    if os.path.exists(script_path):
                        result = subprocess.run([sys.executable, script_path], 
                                              capture_output=True, text=True, encoding='utf-8', errors='ignore')
                        if result.returncode == 0:
                            self.log_message("✅ Monitoramento concluído!")
                            self.log_message(result.stdout)
                        else:
                            self.log_message(f"❌ Erro: {result.stderr}")
                    else:
                        self.log_message("❌ Script não encontrado!")
                
        except Exception as e:
            self.log_message(f"❌ Erro: {str(e)}")
        finally:
            # Restaurar interface
            self.root.after(0, self._finish_monitor)
    
    def _finish_monitor(self):
        """Finaliza o monitoramento."""
        self.monitor_button.config(state='normal')
        self.progress.stop()
        self.status_var.set("Monitoramento concluído")
        
    def analisar_periodo(self):
        """Analisa DOE/AL de um período específico."""
        self.periodo_button.config(state='disabled')
        self.progress.start()
        self.status_var.set("Analisando período...")
        
        thread = threading.Thread(target=self._run_analise_periodo)
        thread.daemon = True
        thread.start()
        
    def _run_analise_periodo(self):
        """Executa análise de período em thread separada."""
        try:
            data_inicio = self.data_inicio.get()
            data_fim = self.data_fim.get()
            modo_rapido = self.modo_rapido.get()
            
            self.log_message(f"Analisando período: {data_inicio} até {data_fim}")
            self.log_message(f"Modo: {'RÁPIDO' if modo_rapido else 'COMPLETO'}")
            
            # Criar script temporário para análise de período
            script_analise = self.criar_script_analise_periodo(data_inicio, data_fim, modo_rapido)
            
            if script_analise:
                result = subprocess.run([sys.executable, script_analise], 
                                      capture_output=True, text=True, encoding='utf-8', errors='ignore')
                
                if result.returncode == 0:
                    self.log_message("Análise de período concluída!")
                    self.log_message("Resultado:")
                    self.log_message(result.stdout)
                else:
                    self.log_message(f"Erro na análise: {result.stderr}")
                    
                # Limpar script temporário
                try:
                    os.remove(script_analise)
                except:
                    pass
            else:
                self.log_message("Erro ao criar script de análise")
                
        except Exception as e:
            self.log_message(f"Erro: {str(e)}")
        finally:
            self.root.after(0, self._finish_analise_periodo)
    
    def _finish_analise_periodo(self):
        """Finaliza a análise de período."""
        self.periodo_button.config(state='normal')
        self.progress.stop()
        self.status_var.set("Análise de período concluída")
        
    def criar_script_analise_periodo(self, data_inicio, data_fim, modo_rapido):
        """Cria script temporário para análise de período."""
        try:
            script_content = f'''# -*- coding: utf-8 -*-
"""
Script temporário para análise de período DOE/AL
Período: {data_inicio} até {data_fim}
"""

import requests
import pdfplumber
import re
from datetime import datetime
from pathlib import Path
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def testar_id_doeal(id_teste):
    url = f'https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{{id_teste}}'
    try:
        response = requests.head(url, timeout=5, verify=False)
        return response.status_code == 200, url
    except:
        return False, url

def baixar_pdf(url, nome_arquivo):
    try:
        response = requests.get(url, timeout=15, verify=False)
        if response.status_code == 200:
            with open(nome_arquivo, 'wb') as f:
                f.write(response.content)
            return True
        return False
    except Exception as e:
        print(f"Erro ao baixar PDF: {{e}}")
        return False

def extrair_texto_pdf(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            texto_completo = ""
            total_paginas = len(pdf.pages)
            for i, pagina in enumerate(pdf.pages, 1):
                try:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto_completo += texto_pagina + "\\n"
                    print(f"Página {{i}}/{{total_paginas}} processada")
                except Exception as e:
                    print(f"Erro ao processar página {{i}}: {{e}}")
                    continue
            return texto_completo
    except Exception as e:
        print(f"Erro ao abrir PDF {{pdf_path}}: {{e}}")
        return ""

def buscar_nomeacoes_uncisal(texto):
    nomeacoes = []
    padroes = [
        # Padrão principal: RESOLVE nomear [NOME COMPLETO], CPF nº [CPF], para exercer o cargo de [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{{3}}\.\d{{3}}\.\d{{3}}-\d{{2}}),\s+para\s+exercer\s+o\s+cargo[^,]*?,\s+([^,]+?)(?:,\s+da\s+Universidade\s+Estadual\s+de\s+Ciências\s+da\s+Saúde\s+de\s+Alagoas\s+-\s+UNCISAL)?',
        
        # Padrão alternativo: RESOLVE nomear [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{{3}}\.\d{{3}}\.\d{{3}}-\d{{2}}),\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão: nomear [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{{3}}\.\d{{3}}\.\d{{3}}-\d{{2}}),\s+para\s+([^,]+?)(?:\s+da\s+UNCISAL)?',
        
        # Padrão: [NOME COMPLETO], CPF nº [CPF], para [CARGO]
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4}),\s+CPF\s+nº\s+(\d{{3}}\.\d{{3}}\.\d{{3}}-\d{{2}}),\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão mais flexível: RESOLVE nomear [NOME COMPLETO] para [CARGO]
        r'RESOLVE\s+nomear\s+([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4})\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
        
        # Padrão: [NOME COMPLETO] nomeado para [CARGO]
        r'([A-Z][A-Z\s]+(?:[A-Z][a-z]+){1,4})\s+nomeado\s+para\s+([^,]+?)(?:\s+na\s+UNCISAL)?',
    ]
    
    for padrao in padroes:
        matches = re.finditer(padrao, texto, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            nome = match.group(1).strip() if match.groups() else "Nome não encontrado"
            cpf = match.group(2).strip() if len(match.groups()) > 1 and match.group(2) else "CPF não encontrado"
            cargo = match.group(3).strip() if len(match.groups()) > 2 and match.group(3) else "Cargo não especificado"
            
            # Filtrar nomes válidos (pelo menos 3 palavras e sem palavras estranhas)
            palavras_nome = nome.split()
            if (len(palavras_nome) >= 3 and 
                all(len(palavra) > 2 for palavra in palavras_nome) and
                not any(palavra.lower() in ['que', 'para', 'com', 'dos', 'das', 'de', 'da', 'do', 'e', 'o', 'a', 'em', 'no', 'na', 'por', 'sem', 'sob', 'sobre', 'entre', 'contra', 'desde', 'até', 'após', 'antes', 'durante', 'segundo', 'conforme', 'segundo', 'mediante', 'salvo', 'exceto', 'menos', 'além', 'aquém', 'ante', 'após', 'até', 'com', 'contra', 'de', 'desde', 'em', 'entre', 'para', 'perante', 'por', 'sem', 'sob', 'sobre', 'trás', 'ocupante', 'cargo', 'processo', 'consta', 'nomeou'] for palavra in palavras_nome)):
                
                # Verificar se já não foi encontrado (por CPF)
                if not any(n['cpf'] == cpf for n in nomeacoes):
                    nomeacoes.append({{
                        'nome': nome,
                        'cpf': cpf,
                        'cargo': cargo,
                        'contexto': match.group(0)[:300],
                        'padrao': padrao
                    }})
    
    return nomeacoes

def analisar_periodo(data_inicio, data_fim, modo_rapido=True):
    print(f"Analisando período: {{data_inicio}} até {{data_fim}}")
    print(f"MODO: {{'RÁPIDO' if modo_rapido else 'COMPLETO'}}")
    inicio = datetime.strptime(data_inicio, "%Y-%m-%d")
    fim = datetime.strptime(data_fim, "%Y-%m-%d")
    id_base = 50890
    nomeacoes_periodo = []
    pdfs_baixados = []
    
    if modo_rapido:
        range_ids = range(-5, 6)
        total_ids = 10
    else:
        range_ids = range(-30, 31)
        total_ids = 60
    
    # Usar ID base atualizado (50878 - dia 23/07)
    id_base = 50878
    
    for i, offset in enumerate(range_ids):
        id_teste = id_base + offset
        existe, url = testar_id_doeal(id_teste)
        if existe:
            print(f"ID {{id_teste}} encontrado: {{url}}")
            nome_arquivo = f"pdfs_doeal/DOEAL_{{id_teste}}.pdf"
            Path("pdfs_doeal").mkdir(exist_ok=True)
            if baixar_pdf(url, nome_arquivo):
                pdfs_baixados.append(nome_arquivo)
                texto = extrair_texto_pdf(nome_arquivo)
                nomeacoes = buscar_nomeacoes_uncisal(texto)
                if nomeacoes:
                    nomeacoes_periodo.extend(nomeacoes)
                    print(f"{{len(nomeacoes)}} nomeação(ões) encontrada(s) no ID {{id_teste}}")
        if i % 2 == 0:
            print(f"Testando ID {{id_teste}}... ({{i + 1}}/{{total_ids}})")
    
    modo_texto = "RÁPIDO" if modo_rapido else "COMPLETO"
    print(f"\\nRESUMO DA ANÁLISE (MODO {{modo_texto}})")
    print(f"=" * 50)
    print(f"Período: {{data_inicio}} até {{data_fim}}")
    print(f"PDFs baixados: {{len(pdfs_baixados)}}")
    print(f"Nomeações encontradas: {{len(nomeacoes_periodo)}}")
    print(f"IDs testados: {{total_ids}} (modo {{modo_texto.lower()}})")
    
    if nomeacoes_periodo:
        print(f"\\nNOMEAÇÕES ENCONTRADAS:")
        for i, nomeacao in enumerate(nomeacoes_periodo, 1):
            print(f"{{i}}. {{nomeacao['nome']}}")
            print(f"   Contexto: {{nomeacao['contexto']}}")
            print()
    else:
        print("\\nNenhuma nomeação encontrada no período.")
    return nomeacoes_periodo, pdfs_baixados

if __name__ == '__main__':
    analisar_periodo('{data_inicio}', '{data_fim}', {modo_rapido})
'''
            
            script_path = f"analise_periodo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            return script_path
            
        except Exception as e:
            print(f"Erro ao criar script: {e}")
            return None
        
    def test_ids_futuros(self):
        """Testa IDs futuros do DOE/AL."""
        self.test_button.config(state='disabled')
        self.progress.start()
        self.status_var.set("Testando IDs futuros...")
        
        thread = threading.Thread(target=self._run_test_ids)
        thread.daemon = True
        thread.start()
        
    def _run_test_ids(self):
        """Executa teste de IDs em thread separada."""
        try:
            self.log_message("🧪 Testando IDs futuros do DOE/AL...")
            
            script_path = "scripts/testes/testar_ids_futuros.py"
            if not os.path.exists(script_path):
                self.log_message("❌ Erro: Script testar_ids_futuros.py não encontrado!")
                return
            
            result = subprocess.run([sys.executable, script_path], 
                                  capture_output=True, text=True, encoding='utf-8', errors='ignore')
            
            if result.returncode == 0:
                self.log_message("✅ Teste de IDs concluído!")
                self.log_message("📊 Resultado:")
                self.log_message(result.stdout)
            else:
                self.log_message(f"❌ Erro no teste: {result.stderr}")
                
        except Exception as e:
            self.log_message(f"❌ Erro: {str(e)}")
        finally:
            self.root.after(0, self._finish_test_ids)
    
    def _finish_test_ids(self):
        """Finaliza o teste de IDs."""
        self.test_button.config(state='normal')
        self.progress.stop()
        self.status_var.set("Teste de IDs concluído")
        
    def show_history(self):
        """Mostra histórico de execuções."""
        self.log_message("📋 HISTÓRICO DE EXECUÇÕES")
        self.log_message("=" * 50)
        
        # Verificar pasta de dados
        data_dir = Path("data")
        if data_dir.exists():
            execucoes = list(data_dir.glob("execucao_*.json"))
            if execucoes:
                execucoes.sort(key=os.path.getctime, reverse=True)
                self.log_message(f"📊 Total de execuções: {len(execucoes)}")
                
                for i, execucao in enumerate(execucoes[:5], 1):  # Últimas 5
                    try:
                        with open(execucao, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        data_exec = data.get('data_execucao', 'N/A')
                        nomeacoes = data.get('nomeacoes_encontradas', 0)
                        pdf_url = data.get('pdf_url', 'N/A')
                        
                        self.log_message(f"📅 Execução {i}: {data_exec}")
                        self.log_message(f"   📄 PDF: {pdf_url}")
                        self.log_message(f"   🔍 Nomeações: {nomeacoes}")
                        self.log_message("")
                        
                    except Exception as e:
                        self.log_message(f"❌ Erro ao ler {execucao}: {e}")
            else:
                self.log_message("📭 Nenhuma execução encontrada")
        else:
            self.log_message("📁 Pasta de dados não encontrada")
        
        self.log_message("=" * 50)
    
    def _monitorar_hoje_melhorado(self):
        """Monitora DOE/AL de hoje usando módulos melhorados."""
        try:
            self.log_message("📥 Usando coleta melhorada (descoberta automática de IDs)...")
            
            # Usar coletor melhorado
            data_hoje = date.today()
            resultado = self.coletor.baixar_pdf(data_hoje)
            
            if not resultado:
                self.log_message("⚠️ Nenhum PDF encontrado para hoje")
                return
            
            pdf_path, hash_pdf = resultado
            self.log_message(f"✅ PDF baixado: {Path(pdf_path).name}")
            self.log_message(f"🔐 Hash: {hash_pdf[:16]}...")
            
            # Extrair texto com normalização
            self.log_message("📄 Extraindo texto (com normalização)...")
            texto = self.parser_pdf.extrair_texto(pdf_path)
            
            if not texto:
                self.log_message("❌ Não foi possível extrair texto")
                return
            
            # Normalizar
            texto_normalizado = self.normalizador.normalizar(texto)
            self.log_message(f"✅ Texto normalizado: {len(texto_normalizado)} caracteres")
            
            # Buscar nomeações com filtro inteligente
            self.log_message("🔍 Buscando nomeações (filtro inteligente)...")
            nomeacoes = self._buscar_nomeacoes_melhorado(texto_normalizado)
            
            # Mostrar resultados
            if nomeacoes:
                self.log_message(f"✅ {len(nomeacoes)} nomeação(ões) encontrada(s)!")
                self.log_message("=" * 50)
                for i, nomeacao in enumerate(nomeacoes, 1):
                    self.log_message(f"\n{i}. {nomeacao.get('nome', 'N/A')}")
                    if nomeacao.get('cargo'):
                        self.log_message(f"   Cargo: {nomeacao['cargo']}")
                    if nomeacao.get('unidade'):
                        self.log_message(f"   Unidade: {nomeacao['unidade']}")
                    if self.classificador_llm and nomeacao.get('classificacao_llm'):
                        classificacao = nomeacao['classificacao_llm']
                        self.log_message(f"   Tipo (LLM): {classificacao.get('tipo_ato', 'N/A')}")
                self.log_message("=" * 50)
            else:
                self.log_message("ℹ️ Nenhuma nomeação encontrada hoje")
                
        except Exception as e:
            self.log_message(f"❌ Erro no monitoramento melhorado: {e}")
            import traceback
            self.log_message(traceback.format_exc())
    
    def _monitorar_periodo_melhorado(self, data_inicio, data_fim, modo_rapido):
        """Monitora período usando módulos melhorados."""
        try:
            self.log_message(f"📅 Analisando período: {data_inicio} até {data_fim}")
            
            inicio = datetime.strptime(data_inicio, "%Y-%m-%d").date()
            fim = datetime.strptime(data_fim, "%Y-%m-%d").date()
            
            nomeacoes_periodo = []
            pdfs_processados = []
            
            # Iterar sobre as datas
            data_atual = inicio
            total_dias = (fim - inicio).days + 1
            contador_dias = 0
            
            while data_atual <= fim:
                contador_dias += 1
                self.log_message(f"📥 Processando {data_atual}... ({contador_dias}/{total_dias})")
                self.log_message(f"🔍 Consultando API do DOE/AL para {data_atual}...")
                
                resultado = self.coletor.baixar_pdf(data_atual)
                if resultado:
                    pdf_path, hash_pdf = resultado
                    self.log_message(f"✅ PDF encontrado e baixado: {os.path.basename(pdf_path)}")
                    pdfs_processados.append(pdf_path)
                    
                    # Extrair e processar
                    self.log_message(f"📄 Extraindo texto do PDF...")
                    texto = self.parser_pdf.extrair_texto(pdf_path)
                    if texto:
                        self.log_message(f"📝 Texto extraído: {len(texto)} caracteres")
                        texto_normalizado = self.normalizador.normalizar(texto)
                        self.log_message(f"🔎 Buscando nomeações no texto...")
                        nomeacoes = self._buscar_nomeacoes_melhorado(texto_normalizado)
                        if nomeacoes:
                            self.log_message(f"✨ Encontradas {len(nomeacoes)} nomeação(ões)!")
                        else:
                            self.log_message(f"ℹ️ Nenhuma nomeação encontrada nesta edição.")
                        nomeacoes_periodo.extend(nomeacoes)
                    else:
                        self.log_message(f"⚠️ Não foi possível extrair texto do PDF.")
                else:
                    self.log_message(f"❌ Nenhuma edição encontrada para {data_atual}")
                    self.log_message(f"   (Pode não haver publicação neste dia ou a API não retornou dados)")
                
                data_atual += timedelta(days=1)
            
            # Mostrar resumo
            self.log_message("\n" + "=" * 50)
            self.log_message("📊 RESUMO DA ANÁLISE")
            self.log_message("=" * 50)
            self.log_message(f"Período: {data_inicio} até {data_fim}")
            self.log_message(f"PDFs processados: {len(pdfs_processados)}")
            self.log_message(f"Nomeações encontradas: {len(nomeacoes_periodo)}")
            
            if nomeacoes_periodo:
                self.log_message("\n📋 NOMEAÇÕES:")
                for i, nomeacao in enumerate(nomeacoes_periodo, 1):
                    self.log_message(f"{i}. {nomeacao.get('nome', 'N/A')}")
                    if nomeacao.get('cargo'):
                        self.log_message(f"   Cargo: {nomeacao['cargo']}")
            
        except Exception as e:
            self.log_message(f"❌ Erro na análise de período: {e}")
            import traceback
            self.log_message(traceback.format_exc())
    
    def _buscar_nomeacoes_melhorado(self, texto: str):
        """Busca nomeações usando filtro inteligente."""
        import re
        
        nomeacoes = []
        
        if not texto:
            return nomeacoes
        
        # Usar filtro inteligente
        trechos_encontrados = self.filtro.filtrar_trechos(texto, tamanho_minimo=50)
        
        # Buscar nomeações em cada trecho
        padroes = [
            r'(RESOLVE nomear.+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
            r'(Art\. 1º Fica nomead[ao].+?(?:\.|(?=RESOLVE nomear|Art\. 1º|Art\. 2º|PALÁCIO|$)))',
            r'(PORTARIA.*?nomea[çc][ãa][oõ].+?(?:\.|(?=PORTARIA|Art\.|PALÁCIO|$)))',
        ]
        
        for trecho, palavra_chave in trechos_encontrados:
            for padrao in padroes:
                matches = re.findall(padrao, trecho, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    nomeacao = {
                        'texto_completo': match.strip(),
                        'nome': None,
                        'cargo': None,
                        'unidade': None,
                        'cpf': None,
                        'orgao': 'UNCISAL',
                    }
                    
                    # Extrair detalhes
                    nome_match = re.search(r'(?:nomear|Fica nomead[ao],?)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,})(?:,| para| CPF|\.|$)', match, re.IGNORECASE)
                    if nome_match:
                        nomeacao['nome'] = nome_match.group(1).strip().title()
                    
                    cargo_match = re.search(r'(?:para exercer o cargo de|para o cargo de|ao cargo de)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇa-záéíóúâêôãõç/ \-]+?)(?:,| na | no |\.|$)', match, re.IGNORECASE)
                    if cargo_match:
                        nomeacao['cargo'] = cargo_match.group(1).strip().title()
                    
                    # Classificar com LLM se disponível
                    if self.classificador_llm and nomeacao['nome']:
                        try:
                            categorias = ["Nomeação", "Exoneração", "Designação", "Portaria", "Outros"]
                            classificacao = self.classificador_llm.classificar(match, categorias)
                            if classificacao:
                                nomeacao['classificacao_llm'] = classificacao
                        except:
                            pass
                    
                    if nomeacao['nome']:
                        nomeacoes.append(nomeacao)
        
        return nomeacoes
        
    def clear_output(self):
        """Limpa a área de output."""
        self.output_text.delete(1.0, tk.END)
        self.log_message("🗑️ Output limpo")
    
    def mostrar_status_melhorias(self):
        """Mostra status das melhorias implementadas."""
        self.log_message("\n" + "=" * 60)
        self.log_message("ℹ️ STATUS DAS MELHORIAS")
        self.log_message("=" * 60)
        
        # Fase 1
        self.log_message("\n📊 FASE 1 - Melhorias Imediatas:")
        if MELHORIAS_DISPONIVEIS:
            self.log_message("  ✅ Descoberta automática de IDs via API")
            self.log_message("  ✅ Validação de PDFs com Hash SHA-256")
            self.log_message("  ✅ Normalização de texto")
            self.log_message("  ✅ Filtro inteligente de palavras-chave")
        else:
            self.log_message("  ❌ Módulos melhorados não disponíveis")
        
        # Fase 2
        self.log_message("\n📊 FASE 2 - Funcionalidades Avançadas:")
        if self.parser_pdf:
            try:
                from extracao.ocr import OCRProcessor
                ocr = OCRProcessor()
                if ocr.esta_disponivel():
                    self.log_message("  ✅ OCR disponível e funcionando")
                else:
                    self.log_message("  ⚠️ OCR não disponível (instale Tesseract)")
            except:
                self.log_message("  ⚠️ OCR não disponível")
        else:
            self.log_message("  ❌ Parser PDF não disponível")
        
        if self.classificador_llm:
            self.log_message("  ✅ Classificação com LLM disponível")
        else:
            self.log_message("  ⚠️ LLM não configurado (opcional)")
            self.log_message("     Configure: export OPENAI_API_KEY='sua_chave'")
        
        # Fase 3
        self.log_message("\n📊 FASE 3 - Arquitetura:")
        self.log_message("  ✅ Estrutura modular organizada")
        self.log_message("  ✅ Módulos separados por responsabilidade")
        
        self.log_message("\n" + "=" * 60)

def main():
    """Função principal."""
    root = tk.Tk()
    app = DOEALMonitorApp(root)
    
    # Centralizar janela
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()

if __name__ == '__main__':
    main() 