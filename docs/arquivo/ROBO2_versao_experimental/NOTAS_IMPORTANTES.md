# Notas Importantes - Ajustes Necessários

## ⚠️ Ajustes Obrigatórios Antes do Uso

### 1. URL do DOE-AL

O sistema precisa ser configurado com a URL correta do Diário Oficial do Estado de Alagoas.

**Arquivo:** `src/coleta/doe_al.py`
**Método:** `obter_url_pdf_diario()`

**Ação necessária:**
- Identificar o padrão de URL do site oficial do DOE-AL
- Ajustar o método `obter_url_pdf_diario()` conforme o padrão real
- Exemplos comuns:
  - `https://site.com/doe/YYYY-MM-DD.pdf`
  - `https://site.com/doe/YYYY/MM/DD.pdf`
  - `https://site.com/doe?data=YYYY-MM-DD`

### 2. Estrutura do Site do DOE-AL

Se o site não permitir download direto por URL, será necessário:

**Opção A:** Implementar web scraping
- Usar BeautifulSoup ou Selenium
- Navegar até a página do diário
- Localizar link do PDF
- Baixar o arquivo

**Opção B:** API oficial (se disponível)
- Verificar se existe API do DOE-AL
- Implementar cliente da API

**Arquivo a modificar:** `src/coleta/doe_al.py`

### 3. Padrão de Data do Diário

Verificar o formato de data usado pelo DOE-AL:
- `YYYY-MM-DD`
- `DD-MM-YYYY`
- `DD/MM/YYYY`
- Outro formato

Ajustar conforme necessário em `obter_url_pdf_diario()`.

### 4. Chave de API do LLM

**Obrigatório:** Configurar uma das opções:

**OpenAI:**
- Obter chave em: https://platform.openai.com/api-keys
- Adicionar no `.env`: `OPENAI_API_KEY=sua_chave`
- Configurar: `LLM_PROVIDER=openai`

**Anthropic:**
- Obter chave em: https://console.anthropic.com/
- Adicionar no `.env`: `ANTHROPIC_API_KEY=sua_chave`
- Configurar: `LLM_PROVIDER=anthropic`

### 5. Modelo do LLM

Verificar disponibilidade e custos:
- OpenAI: `gpt-4-turbo-preview`, `gpt-3.5-turbo`
- Anthropic: `claude-3-opus-20240229`, `claude-3-sonnet-20240229`

Ajustar `LLM_MODEL` no `.env` conforme necessário.

### 6. Palavras-chave Adicionais

Se necessário, adicionar mais palavras-chave em `config/config.yaml`:
```yaml
palavras_chave:
  - "UNCISAL"
  - "Universidade Estadual de Ciências da Saúde"
  - "Universidade Estadual de Ciências da Saúde de Alagoas"
  # Adicionar outras variações se necessário
```

### 7. Categorias de Atos

Se necessário ajustar categorias em `config/config.yaml`:
```yaml
categorias:
  - "Nomeação"
  - "Exoneração"
  # Adicionar outras categorias específicas
```

## 🔧 Melhorias Futuras Sugeridas

### 1. Tratamento de Erros Mais Robusto
- Retry automático em caso de falha de download
- Fallback para múltiplas URLs
- Notificações por email em caso de erro

### 2. Validação de PDFs
- Verificar se PDF está corrompido
- Validar estrutura do documento
- Detectar se é realmente um diário oficial

### 3. Otimização de OCR
- Cache de resultados de OCR
- Processamento paralelo de páginas
- Ajuste fino de parâmetros do Tesseract

### 4. Dashboard Web
- Interface web para visualização
- Filtros avançados
- Exportação de dados
- Gráficos e estatísticas

### 5. Alertas
- Notificações por email/Slack
- Alertas para tipos específicos de atos
- Relatórios semanais/mensais

### 6. Reprocessamento
- Script para reprocessar PDFs antigos
- Reprocessamento incremental
- Validação de dados já processados

## 📋 Checklist de Configuração Inicial

- [ ] Instalar Python 3.8+
- [ ] Instalar PostgreSQL
- [ ] Instalar Tesseract OCR
- [ ] Instalar Poppler (para pdf2image)
- [ ] Criar ambiente virtual
- [ ] Instalar dependências (`pip install -r requirements.txt`)
- [ ] Configurar `.env` com credenciais
- [ ] Criar banco de dados PostgreSQL
- [ ] Executar `scripts/setup_db.py`
- [ ] **Ajustar URL do DOE-AL** (CRÍTICO)
- [ ] **Configurar chave de API do LLM** (CRÍTICO)
- [ ] Testar sistema (`scripts/testar_sistema.py`)
- [ ] Executar teste manual (`scripts/run_daily.py`)
- [ ] Configurar agendamento automático

## 🐛 Troubleshooting

### PDF não é baixado
- Verificar URL no método `obter_url_pdf_diario()`
- Verificar se site requer autenticação
- Verificar formato de data

### OCR não funciona
- Verificar instalação do Tesseract
- Verificar instalação do Poppler
- Verificar caminho no `.env` (TESSERACT_CMD)

### Classificação falha
- Verificar chave de API
- Verificar créditos/quota da API
- Verificar modelo disponível

### Banco de dados não conecta
- Verificar se PostgreSQL está rodando
- Verificar credenciais no `.env`
- Verificar se banco foi criado

## 📞 Suporte

Para questões técnicas:
1. Verificar logs em `data/logs/`
2. Executar `scripts/testar_sistema.py`
3. Consultar documentação em `README.md` e `INSTALACAO.md`

