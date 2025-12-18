# Guia de Instalação - Sistema de Análise do DOE-AL

## Pré-requisitos

### 1. Python
- Python 3.8 ou superior
- Verificar instalação: `python --version`

### 2. PostgreSQL
- PostgreSQL 12 ou superior
- Criar banco de dados: `createdb doe_al_uncisal`

### 3. Tesseract OCR
**Windows:**
- Baixar de: https://github.com/UB-Mannheim/tesseract/wiki
- Instalar e anotar o caminho (ex: `C:\Program Files\Tesseract-OCR\tesseract.exe`)

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-por
```

**macOS:**
```bash
brew install tesseract
brew install tesseract-lang
```

### 4. Poppler (necessário para pdf2image)
**Windows:**
- Baixar de: https://github.com/oschwartz10612/poppler-windows/releases
- Adicionar ao PATH ou configurar variável de ambiente

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

## Instalação do Sistema

### 1. Clonar/baixar o projeto
```bash
cd "C:\Users\pedro.vasconcelos\Desktop\Pedro\ROBO 2"
```

### 2. Criar ambiente virtual
```bash
python -m venv venv
```

### 3. Ativar ambiente virtual

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 4. Instalar dependências
```bash
pip install -r requirements.txt
```

### 5. Configurar variáveis de ambiente

Copie o arquivo `ENV_TEMPLATE.txt` para `.env`:
```bash
copy ENV_TEMPLATE.txt .env
```

Edite o arquivo `.env` com suas credenciais:
- Credenciais do PostgreSQL
- Chave de API do LLM (OpenAI ou Anthropic)
- Caminho do Tesseract (se necessário)
- URL do DOE-AL (se necessário)

### 6. Configurar banco de dados

```bash
python scripts/setup_db.py
```

Este script irá:
- Verificar conexão com o banco
- Criar todas as tabelas necessárias

## Verificação da Instalação

### Testar conexão com banco
```python
from src.persistencia.database import DatabaseManager
db = DatabaseManager()
print("Conexão OK!" if db.verificar_conexao() else "Erro na conexão")
```

### Testar OCR
```python
import pytesseract
print(pytesseract.get_tesseract_version())
```

### Testar LLM
```python
from src.classificacao.classificador import ClassificadorAtos
classificador = ClassificadorAtos()
# Testar com um texto simples
```

## Execução

### Execução manual (teste)
```bash
python scripts/run_daily.py
```

### Configurar execução automática (Windows Task Scheduler)

1. Abrir "Agendador de Tarefas"
2. Criar tarefa básica
3. Configurar:
   - Nome: "DOE-AL Pipeline Diário"
   - Gatilho: Diariamente às 8:00
   - Ação: Iniciar programa
   - Programa: `C:\caminho\para\venv\Scripts\python.exe`
   - Argumentos: `scripts\run_daily.py`
   - Diretório inicial: `C:\Users\pedro.vasconcelos\Desktop\Pedro\ROBO 2`

### Configurar execução automática (Linux Cron)

```bash
crontab -e
```

Adicionar linha:
```
0 8 * * * cd /caminho/para/projeto && /caminho/para/venv/bin/python scripts/run_daily.py >> data/logs/cron.log 2>&1
```

## Consultar Dados

Para consultar atos armazenados:
```bash
python scripts/consultar_atos.py
```

## Solução de Problemas

### Erro: "pdf2image não está instalado"
- Instalar Poppler (ver pré-requisitos)
- Reiniciar terminal após instalação

### Erro: "Tesseract não encontrado"
- Verificar instalação do Tesseract
- Configurar caminho no `.env` (TESSERACT_CMD)

### Erro: "Não foi possível conectar ao banco"
- Verificar se PostgreSQL está rodando
- Verificar credenciais no `.env`
- Verificar se banco foi criado: `createdb doe_al_uncisal`

### Erro: "Chave de API não encontrada"
- Verificar variáveis OPENAI_API_KEY ou ANTHROPIC_API_KEY no `.env`
- Verificar se provider está correto (LLM_PROVIDER)

## Próximos Passos

1. Ajustar URL do DOE-AL conforme necessário
2. Testar com um PDF de exemplo
3. Configurar agendamento automático
4. Monitorar logs em `data/logs/`

