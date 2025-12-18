<div align="center">

# 🚀 Sistema de Monitoramento DOE/AL - UNCISAL

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Em%20Produção-yellow.svg?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0-orange.svg?style=for-the-badge)
![Progress](https://img.shields.io/badge/Progress-85%25-brightgreen.svg?style=for-the-badge)

**Sistema completo e automatizado para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas (DOE/AL)**

[📖 Documentação](#-documentação) • [🚀 Início Rápido](#-início-rápido) • [⚙️ Configuração](#️-configuração) • [📊 Funcionalidades](#-funcionalidades)

---

<div align="center">

**👨‍💻 Criado por [Pedro Vasconcelos](https://github.com/pedrouncisals/ROBO-DOE)**

[![GitHub](https://img.shields.io/badge/GitHub-Repository-black.svg?style=for-the-badge&logo=github)](https://github.com/pedrouncisals/ROBO-DOE)

</div>

</div>

---

## 📋 Índice

- [✨ Características](#-características)
- [🏗️ Arquitetura](#️-arquitetura)
- [🚀 Início Rápido](#-início-rápido)
- [⚙️ Configuração](#️-configuração)
- [📊 Funcionalidades](#-funcionalidades)
- [🛠️ Desenvolvimento](#️-desenvolvimento)
- [📚 Documentação](#-documentação)
- [🤝 Contribuindo](#-contribuindo)
- [📝 Licença](#-licença)

---

## ✨ Características

### 🔍 **Monitoramento Inteligente**
- ✅ **Descoberta Automática de IDs** via API do DOE/AL
- ✅ **Sistema Proativo** que testa IDs futuros automaticamente
- ✅ **Validação de PDFs** com hash SHA-256 para evitar duplicatas
- ✅ **Extração Avançada** com suporte a OCR para PDFs escaneados
- ✅ **Filtros Inteligentes** para evitar falsos positivos

### 🖥️ **Interface Desktop**
- ✅ **Interface Gráfica Completa** com Tkinter
- ✅ **Análise de Períodos** específicos
- ✅ **Visualização de Resultados** em tempo real
- ✅ **Estatísticas do Sistema** integradas

### 🔔 **Notificações**
- ✅ **Telegram** (configurável)
- ✅ **E-mail** (opcional)
- ✅ **Arquivos de Notificação** salvos automaticamente

### 🛡️ **Robustez**
- ✅ **Tratamento de Erros** avançado
- ✅ **Retry Automático** em falhas
- ✅ **Logs Detalhados** de todas as execuções
- ✅ **Limpeza Automática** de arquivos temporários

### 🧠 **Inteligência Artificial**
- ✅ **Classificação com LLM** (OpenAI/Anthropic)
- ✅ **Extração Estruturada** de dados
- ✅ **Normalização de Texto** inteligente

---

## 🏗️ Arquitetura

```
📁 ROBO/
├── 🚀 main.py                    # Sistema principal integrado
├── 🚀 start_doeal.py             # Iniciador do sistema (para .exe)
├── ⚙️ config.json                # Configurações do sistema
├── 📋 requirements.txt            # Dependências Python
├── 📝 .gitignore                 # Arquivos ignorados pelo Git
│
├── 📁 scripts/
│   ├── 📁 principais/            # Scripts principais funcionais
│   │   ├── monitor_doeal_automatico.py
│   │   ├── monitor_doeal_automatico_melhorado.py
│   │   ├── app_doeal_desktop.py
│   │   ├── monitor_uncisal_doeal.py
│   │   └── monitor_doeal_notepad.py
│   │
│   ├── 📁 testes/                # Scripts de teste e validação
│   │   ├── testar_ids_doeal.py
│   │   ├── testar_ids_futuros.py
│   │   ├── testar_completo.py
│   │   └── ...
│   │
│   ├── 📁 debug/                 # Scripts de debug e análise
│   │   ├── debug_nomeacoes.py
│   │   ├── debug_texto.py
│   │   └── ver_texto_pdf.py
│   │
│   ├── 📁 configuracao/          # Scripts de configuração
│   │   ├── configurar_monitor.py
│   │   ├── compilar_app.py
│   │   ├── criar_atalho_desktop.py
│   │   ├── criar_exe.py
│   │   └── limpar_sistema.py
│   │
│   ├── 📁 coleta/                # Módulos de coleta
│   │   └── api_doeal.py          # Coleta inteligente via API
│   │
│   ├── 📁 extracao/              # Módulos de extração
│   │   ├── pdf_parser.py         # Parser de PDFs
│   │   └── ocr.py                # OCR para PDFs escaneados
│   │
│   ├── 📁 processamento/         # Módulos de processamento
│   │   ├── normalizacao.py       # Normalização de texto
│   │   └── filtro.py             # Filtro inteligente
│   │
│   ├── 📁 classificacao/         # Módulos de classificação
│   │   └── classificador.py      # Classificação com LLM
│   │
│   └── 📁 utils/                 # Utilitários
│       └── validacao.py          # Validação de arquivos
│
├── 📁 docs/                      # Documentação completa
│   ├── GUIA_AUTOMATIZACAO_DOEAL.md
│   ├── SISTEMA_PROATIVO_DOEAL.md
│   ├── GUIA_APP_DESKTOP_DOEAL.md
│   ├── README_CONFIGURACAO.md
│   ├── COMO_USAR_ATALHO.md
│   ├── INTEGRACAO_INTERFACE_TKINTER.md
│   ├── 📁 historico/             # Documentação histórica
│   └── 📁 arquivo/                # Versões antigas/experimentais
│
├── 📁 dados/                     # Dados de execução
│   ├── config.json
│   ├── ids_funcionais_doeal.json
│   ├── ids_futuros_funcionais.json
│   └── 📁 historico/             # Dados históricos
│
├── 📁 logs/                      # Logs do sistema
├── 📁 pdfs_doeal/               # PDFs baixados do DOE/AL
├── 📁 notificacoes/             # Notificações geradas
└── 📁 resultados/               # Resultados de análises
```

---

## 🚀 Início Rápido

### 📦 Pré-requisitos

- **Python 3.11+**
- **pip** (gerenciador de pacotes Python)
- **Tesseract OCR** (opcional, para PDFs escaneados)

### 🔧 Instalação

1. **Clone o repositório**
   ```bash
   git clone https://github.com/pedrouncisals/ROBO-DOE.git
   cd ROBO-DOE
   ```

2. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure o sistema**
   ```bash
   python scripts/configuracao/configurar_monitor.py
   ```

4. **Execute o sistema**
   ```bash
   python main.py
   ```

### ⚡ Execução Rápida

```bash
# Executar sistema principal
python main.py

# Ou usar o iniciador
python start_doeal.py

# Ou usar o atalho (Windows)
DOEAL_UNCISAL_Launcher.bat
```

---

## ⚙️ Configuração

### 📝 Arquivo `config.json`

```json
{
  "telegram": {
    "token": "SEU_TOKEN_AQUI",
    "chat_id": "SEU_CHAT_ID_AQUI"
  },
  "email": {
    "from": "seu@email.com",
    "to": "destino@email.com",
    "password": "sua_senha",
    "smtp_server": "smtp.seuprovedor.com",
    "smtp_port": 587
  },
  "monitoramento": {
    "horario_execucao": "08:00",
    "dias_semana": ["segunda", "terca", "quarta", "quinta", "sexta"],
    "max_retries": 3,
    "retry_delay": 5
  },
  "sistema": {
    "limpeza_automatica": true,
    "dias_limpeza": 7,
    "modo_proativo": true,
    "testar_ids_futuros": true
  }
}
```

### 🔑 Configurar Telegram

1. Crie um bot com [@BotFather](https://t.me/botfather)
2. Obtenha o token do bot
3. Obtenha seu `chat_id` (use [@userinfobot](https://t.me/userinfobot))
4. Adicione no `config.json`

### 📧 Configurar E-mail (Opcional)

1. Configure as credenciais SMTP no `config.json`
2. Use senhas de aplicativo para Gmail/Outlook

---

## 📊 Funcionalidades

### 🔍 **Monitoramento Automático**

O sistema monitora diariamente o DOE/AL e extrai nomeações da UNCISAL:

```bash
python scripts/principais/monitor_doeal_automatico.py
```

**Características:**
- ✅ Descoberta automática de IDs via API
- ✅ Validação de PDFs com hash SHA-256
- ✅ Extração inteligente de nomeações
- ✅ Filtros para evitar falsos positivos
- ✅ Notificações automáticas

### 🧪 **Testes de IDs**

Testa IDs do DOE/AL para descobrir novos diários:

```bash
# Testar IDs específicos
python scripts/testes/testar_ids_doeal.py

# Testar IDs futuros (sistema proativo)
python scripts/testes/testar_ids_futuros.py
```

### 🖥️ **Interface Desktop**

Interface gráfica completa para todas as funcionalidades:

```bash
python scripts/principais/app_doeal_desktop.py
```

**Recursos:**
- ✅ Monitoramento em tempo real
- ✅ Análise de períodos específicos
- ✅ Visualização de resultados
- ✅ Estatísticas do sistema
- ✅ Configuração integrada

### 🔮 **Sistema Proativo**

Testa IDs futuros automaticamente para descobrir novos diários antes da publicação:

```bash
python scripts/testes/testar_ids_futuros.py
```

### 🧹 **Limpeza Automática**

Remove arquivos temporários e organiza o sistema:

```bash
python scripts/configuracao/limpar_sistema.py
```

---

## 🛠️ Desenvolvimento

### 📦 Dependências Principais

```txt
requests>=2.25.1          # Requisições HTTP
pdfplumber>=0.7.0          # Extração de PDFs
urllib3>=1.26.0            # Cliente HTTP
pytesseract>=0.3.10         # OCR (opcional)
Pillow>=10.1.0              # Processamento de imagens
pdf2image>=1.16.3           # Conversão PDF para imagem
openai>=1.3.5               # LLM (opcional)
```

### 🧪 Executar Testes

```bash
# Teste completo do sistema
python scripts/testes/testar_completo.py

# Testar melhorias implementadas
python scripts/testes/testar_melhorias.py

# Testar monitor melhorado
python scripts/testes/testar_monitor_melhorado.py
```

### 🐛 Debug

```bash
# Debug de nomeações
python scripts/debug/debug_nomeacoes.py

# Ver texto de PDF
python scripts/debug/ver_texto_pdf.py

# Debug de texto
python scripts/debug/debug_texto.py
```

### 📦 Compilar Aplicativo

```bash
# Compilar para .exe
python scripts/configuracao/compilar_app.py

# Ou usar diretamente
python scripts/configuracao/criar_exe.py
```

---

## 📚 Documentação

### 📖 Documentação Principal

| Documento | Descrição |
|-----------|-----------|
| [📘 Guia de Automação](docs/GUIA_AUTOMATIZACAO_DOEAL.md) | Guia completo de automação do sistema |
| [🔮 Sistema Proativo](docs/SISTEMA_PROATIVO_DOEAL.md) | Documentação do sistema proativo |
| [🖥️ Interface Desktop](docs/GUIA_APP_DESKTOP_DOEAL.md) | Guia da interface desktop |
| [⚙️ Configuração](docs/README_CONFIGURACAO.md) | Guia de configuração detalhado |
| [🔗 Como Usar Atalho](docs/COMO_USAR_ATALHO.md) | Como usar o atalho do sistema |
| [🎨 Integração Tkinter](docs/INTEGRACAO_INTERFACE_TKINTER.md) | Documentação da integração |

### 📜 Documentação Histórica

Documentação de versões anteriores e melhorias implementadas em `docs/historico/`

---

## 🎯 Como Funciona

### 🔍 **Descoberta de IDs**

1. Sistema consulta API do DOE/AL
2. Descobre IDs automaticamente por data
3. Suporta múltiplas edições no mesmo dia
4. Atualiza base de conhecimento

### 📄 **Processamento de PDFs**

1. Baixa PDF do DOE/AL
2. Valida assinatura PDF (`%PDF`)
3. Calcula hash SHA-256 para evitar duplicatas
4. Extrai texto completo (com fallback para OCR)
5. Normaliza texto
6. Aplica regex para encontrar nomeações
7. Filtra resultados válidos

### 🔔 **Notificações**

1. Analisa nomeações encontradas
2. Cria mensagem formatada
3. Envia por Telegram/E-mail
4. Salva histórico em arquivos

### 🧠 **Classificação com IA** (Opcional)

1. Extrai trechos relevantes
2. Envia para LLM (OpenAI/Anthropic)
3. Classifica tipo de ato
4. Extrai dados estruturados

---

## 📈 Status do Projeto

### ✅ Funcionalidades Implementadas (85%)

#### 🔍 Monitoramento e Coleta
- ✅ Descoberta automática de IDs via API
- ✅ Download e validação de PDFs
- ✅ Sistema proativo de testes de IDs futuros
- ✅ Extração de texto de PDFs
- ✅ Suporte a OCR para PDFs escaneados

#### 🧠 Processamento e Análise
- ✅ Normalização de texto
- ✅ Filtros inteligentes de palavras-chave
- ✅ Extração de nomeações da UNCISAL
- ✅ Validação de PDFs com hash SHA-256
- ⚠️ Classificação com LLM (parcialmente implementado)

#### 🖥️ Interface e Usabilidade
- ✅ Interface desktop com Tkinter
- ✅ Menu principal integrado
- ✅ Análise de períodos específicos
- ✅ Visualização de resultados
- ✅ Estatísticas do sistema

#### 🔔 Notificações
- ✅ Notificações via Telegram
- ✅ Notificações via E-mail
- ✅ Salvamento de histórico de notificações

#### 🛠️ Infraestrutura
- ✅ Sistema de logs detalhado
- ✅ Limpeza automática de arquivos temporários
- ✅ Organização modular do código
- ✅ Documentação completa
- ✅ Scripts de configuração

### 🚧 Em Desenvolvimento (15%)

- ⏳ Melhorias na classificação com LLM
- ⏳ Dashboard web (planejado)
- ⏳ Banco de dados estruturado (opcional)
- ⏳ API REST (planejado)
- ⏳ Testes automatizados completos

### 📊 Resultados Esperados

#### ✅ Monitoramento Diário
- 📱 Notificações automáticas quando há nomeações
- 📄 PDFs organizados por data
- 📝 Logs detalhados de execução
- 💾 Histórico completo de todas as execuções

#### ✅ Sistema Robusto
- 🛡️ Tratamento de erros avançado
- 🔄 Retry automático em falhas
- 🔍 Descoberta automática de novos IDs
- 🧹 Limpeza automática de arquivos temporários

#### ✅ Interface Amigável
- 🖥️ Menu principal intuitivo
- 📊 Estatísticas em tempo real
- 🎨 Interface gráfica moderna
- ⚙️ Configuração simplificada

---

## 🔄 Manutenção

### 🧹 Limpeza Automática

O sistema remove automaticamente:
- ✅ Scripts de análise antigos (7+ dias)
- ✅ Logs antigos
- ✅ PDFs temporários/debug
- ✅ Arquivos `.pyc` compilados

### 📊 Organização do Projeto

- ✅ Estrutura modular organizada
- ✅ Documentação consolidada em `docs/`
- ✅ Dados históricos em `dados/historico/`
- ✅ Arquivos temporários removidos automaticamente
- ✅ `.gitignore` configurado adequadamente

### 🔄 Atualizações

- ✅ IDs são descobertos automaticamente
- ✅ Configurações podem ser atualizadas via `config.json`
- ✅ Documentação sempre atualizada

---

## 🚨 Troubleshooting

### ❓ Problemas Comuns

| Problema | Solução |
|----------|---------|
| **IDs não encontrados** | Execute `python scripts/testes/testar_ids_doeal.py` |
| **Notificações não funcionam** | Verifique `config.json` e credenciais do Telegram |
| **PDFs não baixam** | Verifique conectividade e URLs em `dados/ids_funcionais_doeal.json` |
| **OCR não funciona** | Instale Tesseract OCR e configure o caminho |
| **Erro de importação** | Execute `pip install -r requirements.txt` |

### 📝 Logs

- 📁 Logs detalhados em `logs/`
- 📝 Última execução sempre registrada
- 🔍 Erros capturados e documentados

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

## 📞 Suporte

Para dúvidas ou problemas:

1. 📖 Verifique os logs em `logs/`
2. 📚 Consulte a documentação em `docs/`
3. 🧪 Execute os scripts de teste
4. 🖥️ Use a interface desktop para debug

---

<div align="center">

**🎉 Sistema organizado e funcional! Use `python main.py` para começar.**

---

**👨‍💻 Desenvolvido por Pedro Vasconcelos**

Made with ❤️ for UNCISAL

[⬆ Voltar ao topo](#-sistema-de-monitoramento-doeal---uncisal)

</div>
