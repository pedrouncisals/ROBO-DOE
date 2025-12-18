# Sistema de Análise Automática do Diário Oficial do Estado de Alagoas (DOE-AL)

## Descrição

Sistema automatizado que analisa diariamente o Diário Oficial do Estado de Alagoas (DOE-AL), identifica publicações relacionadas à UNCISAL (Universidade Estadual de Ciências da Saúde de Alagoas), classifica atos administrativos e armazena dados de forma estruturada para consulta, auditoria e dashboards.

## Importante

- O sistema **NÃO interpreta efeitos jurídicos**
- Ele apenas **ORGANIZA, CLASSIFICA e EXTRAI** informações publicadas oficialmente
- Sempre mantém referência explícita à fonte: "Diário Oficial do Estado de Alagoas"
- Guarda o PDF original para auditoria
- Linguagem neutra, técnica e institucional

## Arquitetura

```
Pipeline diário automatizado:
1. Scheduler (cron diário)
2. Coleta do DOE-AL (download do PDF oficial do dia)
3. Armazenamento do PDF bruto (imutável)
4. Extração de texto (PDF text-based ou OCR)
5. Normalização do texto
6. Filtro primário por palavras-chave institucionais
7. Classificação semântica por IA
8. Extração estruturada dos dados
9. Persistência em banco de dados
10. Disponibilização para dashboard e alertas
```

## Estrutura do Projeto

```
.
├── src/
│   ├── __init__.py
│   ├── coleta/
│   │   ├── __init__.py
│   │   └── doe_al.py          # Download de PDFs do DOE-AL
│   ├── extracao/
│   │   ├── __init__.py
│   │   ├── pdf_parser.py      # Extração de texto de PDFs
│   │   └── ocr.py             # OCR para PDFs em imagem
│   ├── processamento/
│   │   ├── __init__.py
│   │   ├── normalizacao.py    # Normalização de texto
│   │   └── filtro.py          # Filtro por palavras-chave
│   ├── classificacao/
│   │   ├── __init__.py
│   │   └── classificador.py   # Classificação semântica com LLM
│   ├── persistencia/
│   │   ├── __init__.py
│   │   ├── database.py        # Modelos e conexão com BD
│   │   └── repositorio.py     # Operações de persistência
│   └── pipeline/
│       ├── __init__.py
│       └── executor.py        # Pipeline principal
├── config/
│   └── config.yaml            # Configurações do sistema
├── data/
│   ├── pdfs/                  # PDFs brutos armazenados
│   └── logs/                  # Logs do sistema
├── scripts/
│   ├── setup_db.py           # Script de criação do banco
│   └── run_daily.py          # Script para execução diária
├── .env.example              # Exemplo de variáveis de ambiente
├── requirements.txt          # Dependências Python
└── README.md                # Este arquivo
```

## Instalação

### 1. Pré-requisitos

- Python 3.8 ou superior
- PostgreSQL 12 ou superior
- Tesseract OCR (para PDFs em imagem)
  - Windows: Baixar de https://github.com/UB-Mannheim/tesseract/wiki
  - Linux: `sudo apt-get install tesseract-ocr`
  - macOS: `brew install tesseract`

### 2. Configuração do Ambiente

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configuração do Banco de Dados

```bash
# Criar banco de dados PostgreSQL
createdb doe_al_uncisal

# Executar script de setup
python scripts/setup_db.py
```

### 4. Configuração de Variáveis de Ambiente

Copie `.env.example` para `.env` e configure:

```bash
cp .env.example .env
```

Edite `.env` com suas credenciais:
- Credenciais do PostgreSQL
- Chave de API do LLM (OpenAI ou Anthropic)
- URL do DOE-AL (se necessário)

### 5. Configuração do Agendamento (Cron)

```bash
# Editar crontab
crontab -e

# Adicionar linha para execução diária às 8h
0 8 * * * cd /caminho/para/projeto && /caminho/para/venv/bin/python scripts/run_daily.py >> data/logs/cron.log 2>&1
```

## Uso

### Execução Manual

```bash
python scripts/run_daily.py
```

### Execução do Pipeline Completo

```python
from src.pipeline.executor import PipelineExecutor

executor = PipelineExecutor()
executor.executar()
```

## Categorias de Classificação

O sistema classifica atos administrativos em:
- Nomeação
- Exoneração
- Designação
- Lei
- Decreto
- Portaria
- Edital
- Reajuste / Subsídio / Remuneração
- Outros

## Modelo de Dados

### Tabelas Principais

- **documentos**: Armazena PDFs coletados
- **atos**: Armazena atos administrativos extraídos
- **pessoas**: Armazena pessoas mencionadas nos atos
- **atos_pessoas**: Relacionamento entre atos e pessoas

## Metodologia

1. **Coleta**: Download diário do PDF oficial do DOE-AL
2. **Extração**: Extração de texto (direta ou via OCR)
3. **Normalização**: Correção de quebras de linha e ruídos
4. **Filtro**: Identificação de trechos relacionados à UNCISAL
5. **Classificação**: Uso de LLM para classificação semântica
6. **Extração**: Extração estruturada de dados relevantes
7. **Persistência**: Armazenamento em banco de dados relacional

## Limitações Legais

- O sistema não interpreta efeitos jurídicos dos atos
- Apenas organiza e classifica informações publicadas oficialmente
- Sempre mantém referência à fonte oficial
- PDFs originais são preservados para auditoria

## Logs

Os logs são armazenados em `data/logs/` com níveis:
- INFO: Operações normais
- WARNING: Situações que requerem atenção
- ERROR: Erros que impedem processamento
- DEBUG: Informações detalhadas para depuração

## Manutenção

- Verificar logs diariamente
- Monitorar espaço em disco (PDFs acumulam)
- Validar integridade dos PDFs (hash SHA-256)
- Reprocessar documentos quando necessário (idempotente)

## Licença

Sistema desenvolvido para uso institucional da UNCISAL.

