# -*- coding: utf-8 -*-
"""
Script de configuração para o monitoramento automático do DOE/AL.
Este script ajuda a configurar o sistema de monitoramento.
"""

import os
import json
from pathlib import Path

def criar_arquivo_config():
    """
    Cria arquivo de configuração com as variáveis necessárias.
    """
    config = {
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
        }
    }
    
    with open('config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print("✅ Arquivo config.json criado com sucesso!")

def criar_script_agendamento():
    """
    Cria script para agendamento no Windows.
    """
    script_content = '''@echo off
REM Script para agendar o monitoramento do DOE/AL
REM Execute este script como administrador

echo Configurando agendamento do monitoramento DOE/AL...

REM Remove tarefa existente se houver
schtasks /delete /tn "MonitorDOEAL" /f 2>nul

REM Cria nova tarefa
schtasks /create /tn "MonitorDOEAL" /tr "python \"%~dp0monitor_doeal_automatico.py\"" /sc daily /st 08:00 /ru "SYSTEM" /f

echo.
echo ✅ Agendamento criado com sucesso!
echo A tarefa "MonitorDOEAL" irá executar diariamente às 08:00
echo.
echo Para verificar o agendamento:
echo schtasks /query /tn "MonitorDOEAL"
echo.
echo Para executar manualmente:
echo schtasks /run /tn "MonitorDOEAL"
echo.
pause
'''
    
    with open('agendar_monitor.bat', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("✅ Script agendar_monitor.bat criado!")

def criar_requirements():
    """
    Cria arquivo requirements.txt com as dependências.
    """
    requirements = '''requests>=2.25.1
pdfplumber>=0.5.28
urllib3>=1.26.0
python-telegram-bot>=13.0
'''
    
    with open('requirements.txt', 'w', encoding='utf-8') as f:
        f.write(requirements)
    
    print("✅ Arquivo requirements.txt criado!")

def criar_readme_configuracao():
    """
    Cria README com instruções de configuração.
    """
    readme_content = '''# Configuração do Monitoramento DOE/AL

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
'''
    
    with open('README_CONFIGURACAO.md', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ README_CONFIGURACAO.md criado!")

def main():
    """
    Função principal de configuração.
    """
    print("🔧 CONFIGURADOR DO MONITORAMENTO DOE/AL")
    print("=" * 50)
    
    # Cria diretórios necessários
    Path('pdfs_doeal').mkdir(exist_ok=True)
    Path('logs').mkdir(exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    
    # Cria arquivos de configuração
    criar_arquivo_config()
    criar_script_agendamento()
    criar_requirements()
    criar_readme_configuracao()
    
    print("\n" + "=" * 50)
    print("✅ CONFIGURAÇÃO CONCLUÍDA!")
    print("\n📋 PRÓXIMOS PASSOS:")
    print("1. Instale as dependências: pip install -r requirements.txt")
    print("2. Configure o Telegram no script monitor_doeal_automatico.py")
    print("3. Teste manualmente: python monitor_doeal_automatico.py")
    print("4. Configure o agendamento: execute agendar_monitor.bat")
    print("\n📖 Consulte README_CONFIGURACAO.md para instruções detalhadas")

if __name__ == '__main__':
    main() 