# 🚀 Guia Completo: Como Automatizar a Coleta Diária do DOE/AL

## 📋 Visão Geral

Este guia ensina como configurar um sistema completo para **automatizar a coleta diária** do Diário Oficial do Estado de Alagoas (DOE/AL) e monitorar nomeações da UNCISAL.

## 🎯 O que o Sistema Faz

### ✅ Funcionalidades Principais
1. **Coleta Automática**: Baixa o DOE/AL diariamente usando IDs sequenciais
2. **Descoberta Inteligente**: Descobre automaticamente o ID mais recente
3. **Análise Inteligente**: Extrai e analisa nomeações da UNCISAL
4. **Notificações**: Envia alertas por Telegram quando encontra nomeações
5. **Histórico**: Salva todos os dados para consulta posterior
6. **Tratamento de Erros**: Sistema robusto que tenta IDs alternativos
7. **Logs Detalhados**: Registra todas as execuções

### 📊 Resultados Esperados
- **Notificações automáticas** no Telegram quando há nomeações
- **PDFs organizados** por data na pasta `pdfs_doeal/`
- **Logs detalhados** em `logs/` para acompanhamento
- **Histórico completo** em `data/` com todas as execuções

## 🔍 Como Funcionam os IDs do DOE/AL

### 📈 Padrão de IDs Sequenciais
- **URL Base**: `https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/{id}`
- **IDs Conhecidos**: 50890, 50891, 50892, 50893...
- **Comportamento**: Às vezes pulam números (ex: 50884 → 50890)
- **Descoberta Automática**: O sistema testa IDs sequencialmente

### 🔧 Scripts de Descoberta
- `testar_ids_doeal.py` - Testa faixa de IDs
- `atualizar_urls_doeal.py` - Descobre IDs mais recentes
- `descobrir_proximo_id.py` - Encontra próximo ID automaticamente

## 🛠️ Configuração Passo a Passo

### 1. Preparação Inicial

```bash
# Execute o configurador
python configurar_monitor.py
```

Isso criará:
- ✅ `requirements.txt` (dependências)
- ✅ `agendar_monitor.bat` (script de agendamento)
- ✅ `README_CONFIGURACAO.md` (instruções detalhadas)
- ✅ Pastas necessárias (`pdfs_doeal/`, `logs/`, `data/`)

### 2. Instalação das Dependências

```bash
pip install -r requirements.txt
```

### 3. Testar IDs do DOE/AL

```bash
# Testa faixa de IDs para descobrir quais estão funcionando
python testar_ids_doeal.py
```

**Resultado esperado:**
```
🔧 TESTADOR DE IDs DO DOE/AL
==================================================
🔍 Testando IDs de 50880 a 50900...
Testando ID 50880... ❌
Testando ID 50881... ❌
Testando ID 50882... ❌
Testando ID 50883... ❌
Testando ID 50884... ❌
Testando ID 50885... ❌
Testando ID 50886... ❌
Testando ID 50887... ❌
Testando ID 50888... ❌
Testando ID 50889... ❌
Testando ID 50890... ✅ FUNCIONAL
Testando ID 50891... ✅ FUNCIONAL
Testando ID 50892... ✅ FUNCIONAL
...

📊 RESULTADO:
Total de IDs funcionais encontrados: 11

✅ IDs funcionais:
1. 50890
2. 50891
3. 50892
4. 50893
5. 50894
6. 50895
7. 50896
8. 50897
9. 50898
10. 50899
11. 50900

✅ Resultados salvos em ids_funcionais_doeal.json
```

### 4. Atualizar URLs do DOE/AL

```bash
# Descobre URLs funcionais automaticamente
python atualizar_urls_doeal.py
```

Este script:
- ✅ Testa diferentes IDs do DOE/AL
- ✅ Encontra o ID mais recente
- ✅ Atualiza automaticamente o script principal
- ✅ Cria script de descoberta automática

### 5. Configuração do Telegram

#### 5.1 Criar Bot do Telegram
1. Abra o Telegram
2. Procure por `@BotFather`
3. Envie: `/newbot`
4. Siga as instruções para criar seu bot
5. **Anote o token** fornecido

#### 5.2 Obter Chat ID
1. Adicione seu bot a um grupo ou envie uma mensagem para ele
2. Acesse: `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates`
3. Procure o `"chat_id"` na resposta JSON

#### 5.3 Configurar no Script
1. Abra `monitor_doeal_automatico.py`
2. Substitua `SEU_TOKEN_AQUI` pelo seu token
3. Substitua `SEU_CHAT_ID_AQUI` pelo seu chat_id

### 6. Teste Manual

```bash
# Testa o sistema manualmente
python monitor_doeal_automatico.py
```

**Resultado esperado:**
- 📄 PDF baixado em `pdfs_doeal/`
- 📝 Logs em `logs/`
- 📱 Notificação no Telegram (se configurado)
- 📄 Resultado em `nomeacoes_resultado.txt`

## ⏰ Configuração da Automação

### Opção 1: Windows (Recomendado)

```bash
# Execute como administrador
agendar_monitor.bat
```

**O que faz:**
- ✅ Cria tarefa agendada "MonitorDOEAL"
- ✅ Executa diariamente às 08:00
- ✅ Funciona mesmo com o computador desligado (se configurado para ligar)

### Opção 2: Agendador de Tarefas Manual

1. Abra **Agendador de Tarefas**
2. Clique em **Criar Tarefa**
3. Configure:
   - **Nome**: MonitorDOEAL
   - **Programa**: `python`
   - **Argumentos**: `"C:\caminho\para\monitor_doeal_automatico.py"`
   - **Agendamento**: Diário às 08:00

### Opção 3: Linux/Mac (Cron)

```bash
# Edite o crontab
crontab -e

# Adicione a linha:
0 8 * * 1-5 cd /caminho/para/projeto && python monitor_doeal_automatico.py
```

## 📁 Estrutura de Arquivos

```
ROBO/
├── 📄 monitor_doeal_automatico.py    # Script principal
├── 📄 configurar_monitor.py          # Configurador
├── 📄 atualizar_urls_doeal.py       # Atualizador de URLs
├── 📄 testar_ids_doeal.py           # Testador de IDs
├── 📄 descobrir_proximo_id.py       # Descobridor automático
├── 📄 agendar_monitor.bat           # Script de agendamento
├── 📄 requirements.txt               # Dependências
├── 📄 GUIA_AUTOMATIZACAO_DOEAL.md  # Este guia
├── 📁 pdfs_doeal/                   # PDFs baixados
│   ├── DOEAL_2025-07-21.pdf
│   └── ...
├── 📁 logs/                         # Logs de execução
│   ├── monitor_doeal_20250721.log
│   └── ...
├── 📁 data/                         # Dados de execução
│   ├── execucao_20250721_080000.json
│   └── ...
├── 📄 ids_funcionais_doeal.json     # IDs funcionais encontrados
├── 📄 urls_doeal_encontradas.json   # URLs funcionais
└── 📄 nomeacoes_resultado.txt       # Último resultado
```

## 🔍 Monitoramento e Acompanhamento

### Verificar Execuções
```bash
# Ver logs do dia
type logs\monitor_doeal_20250721.log

# Ver último resultado
type nomeacoes_resultado.txt

# Ver dados de execução
dir data\

# Ver IDs funcionais
type ids_funcionais_doeal.json
```

### Verificar Agendamento (Windows)
```bash
# Ver tarefas agendadas
schtasks /query /tn "MonitorDOEAL"

# Executar manualmente
schtasks /run /tn "MonitorDOEAL"
```

## 🚨 Solução de Problemas

### Problema: "IDs não encontrados"
**Solução**: 
```bash
# Teste manualmente os IDs
python testar_ids_doeal.py

# Atualize as URLs
python atualizar_urls_doeal.py
```

### Problema: "PDF não encontrado"
**Solução**: 
```bash
# Teste manualmente
python monitor_doeal_automatico.py

# Verifique se o DOE/AL foi publicado
# Atualize IDs se necessário
python testar_ids_doeal.py
```

### Problema: "Token do Telegram inválido"
**Solução**:
1. Verifique se o token está correto
2. Teste enviando mensagem manual para o bot
3. Verifique se o chat_id está correto

### Problema: "Tarefa agendada não executa"
**Solução**:
```bash
# Verifique se a tarefa existe
schtasks /query /tn "MonitorDOEAL"

# Recrie a tarefa
agendar_monitor.bat
```

## 📈 Personalização

### Monitorar Outros Órgãos
1. Edite `monitor_doeal_automatico.py`
2. Modifique `KEYWORDS`:
```python
KEYWORDS = [
    r'SEU_ORGAO',
    r'outra_palavra_chave',
    # ...
]
```

### Alterar Horário de Execução
1. **Windows**: Edite `agendar_monitor.bat`
2. **Linux/Mac**: Edite o crontab
3. **Manual**: Configure no Agendador de Tarefas

### Adicionar Notificação por E-mail
1. Configure as variáveis de e-mail no script
2. Descomente a função de envio de e-mail

## 📊 Exemplos de Notificações

### Quando Encontra Nomeações
```
📋 Monitoramento DOE/AL

🔍 3 nomeação(ões) encontrada(s)

Nomeação 1:
👤 Nome: João Silva Santos
💼 Cargo: Enfermeiro
🏥 Unidade: Hospital Portugal Ramalho
🆔 CPF: 123.456.789-00

Nomeação 2:
👤 Nome: Maria Oliveira
💼 Cargo: Técnico de Laboratório
🏥 Unidade: Hospital Escola Dr. Helvio Auto

📄 PDF: https://diario.imprensaoficial.al.gov.br/apinova/api/editions/downloadPdf/50890
⏰ Verificado em: 21/07/2025 08:00
```

### Quando Não Encontra Nomeações
```
📋 Monitoramento DOE/AL

Nenhuma nomeação da UNCISAL encontrada no diário de hoje.
```

## 🎯 Benefícios da Automação

### ✅ Vantagens
- **Economia de tempo**: Não precisa verificar manualmente
- **Não perde nomeações**: Sistema 24/7
- **Notificações instantâneas**: Recebe alertas imediatos
- **Histórico completo**: Todos os dados salvos
- **Confiabilidade**: Sistema robusto com tratamento de erros
- **Descoberta automática**: Encontra novos IDs automaticamente

### 📈 ROI (Retorno sobre Investimento)
- **Tempo economizado**: 30 minutos/dia = 10 horas/mês
- **Informação estratégica**: Nomeações em tempo real
- **Competitividade**: Vantagem sobre concorrentes
- **Automação**: Sistema funciona sem intervenção

## 🔧 Manutenção

### Atualizações Semanais
```bash
# Atualizar IDs (recomendado semanalmente)
python testar_ids_doeal.py

# Atualizar URLs
python atualizar_urls_doeal.py

# Verificar logs
dir logs\

# Limpar PDFs antigos (opcional)
# Manter apenas últimos 30 dias
```

### Backup
- ✅ Logs em `logs/`
- ✅ Dados em `data/`
- ✅ PDFs em `pdfs_doeal/`
- ✅ Scripts principais
- ✅ IDs funcionais em `ids_funcionais_doeal.json`

## 📞 Suporte

### Verificar Status
```bash
# Teste manual
python monitor_doeal_automatico.py

# Ver logs
type logs\monitor_doeal_20250721.log

# Ver configuração
type config.json

# Ver IDs funcionais
type ids_funcionais_doeal.json
```

### Recursos Adicionais
- 📖 `README_CONFIGURACAO.md` - Instruções detalhadas
- 📄 `nomeacoes_resultado.txt` - Último resultado
- 📁 `logs/` - Histórico de execuções
- 📁 `data/` - Dados estruturados
- 📄 `ids_funcionais_doeal.json` - IDs funcionais

---

## 🎉 Conclusão

Com este sistema configurado, você terá:

1. **Coleta automática diária** do DOE/AL usando IDs sequenciais
2. **Descoberta automática** de novos IDs
3. **Análise inteligente** de nomeações da UNCISAL
4. **Notificações instantâneas** no Telegram
5. **Histórico completo** de todas as execuções
6. **Sistema robusto** com tratamento de erros

**Resultado**: Nunca mais perderá uma nomeação da UNCISAL! 🚀

---

**Autor**: Pedro Vasconcelos  
**Última atualização**: 21/07/2025  
**Versão**: 3.0 - Sistema com IDs Sequenciais 