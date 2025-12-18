# Configuração do Monitoramento DOE/AL

## 1. Instalação das Dependências

Execute no terminal:
```bash
pip install -r requirements.txt
```

## 2. Configuração do Telegram

### Obter Token do Bot:
1. Abra o Telegram e procure por @BotFather
2. Envie: `/newbot`
3. Siga as instruções para criar seu bot
4. Anote o token fornecido

### Obter Chat ID:
1. Adicione seu bot a um grupo ou envie uma mensagem para ele
2. Acesse: `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates`
3. Procure o "chat_id" na resposta JSON

### Configurar no Script:
1. Abra `monitor_doeal_automatico.py`
2. Substitua `SEU_TOKEN_AQUI` pelo seu token
3. Substitua `SEU_CHAT_ID_AQUI` pelo seu chat_id

## 3. Teste Manual

Execute o script para testar:
```bash
python monitor_doeal_automatico.py
```

## 4. Configurar Agendamento Automático

### No Windows:
1. Execute `agendar_monitor.bat` como administrador
2. Ou configure manualmente no Agendador de Tarefas

### No Linux/Mac:
```bash
crontab -e
# Adicione a linha:
0 8 * * 1-5 cd /caminho/para/projeto && python monitor_doeal_automatico.py
```

## 5. Estrutura de Pastas

```
ROBO/
├── monitor_doeal_automatico.py    # Script principal
├── configurar_monitor.py          # Este script
├── requirements.txt               # Dependências
├── agendar_monitor.bat           # Script de agendamento
├── pdfs_doeal/                   # PDFs baixados
├── logs/                         # Logs de execução
├── data/                         # Dados de execução
└── nomeacoes_resultado.txt       # Resultado do último monitoramento
```

## 6. Monitoramento

- **Logs**: Verifique a pasta `logs/` para acompanhar execuções
- **PDFs**: Os diários ficam em `pdfs_doeal/`
- **Dados**: Histórico em `data/`
- **Notificações**: Chegam no Telegram configurado

## 7. Solução de Problemas

### Erro de SSL:
- O script já trata automaticamente
- Se persistir, verifique a conexão com internet

### PDF não encontrado:
- O script tenta URLs alternativas
- Verifique se o DOE/AL foi publicado

### Token do Telegram inválido:
- Verifique se o token está correto
- Teste enviando mensagem manual para o bot

## 8. Personalização

Para monitorar outros órgãos:
1. Modifique as `KEYWORDS` no script
2. Ajuste as `UNIDADES_UNCISAL` conforme necessário
3. Teste com diferentes palavras-chave

## Suporte

Em caso de dúvidas, verifique:
1. Os logs em `logs/`
2. O arquivo `nomeacoes_resultado.txt`
3. As configurações no script principal
