# Monitoramento de Nomeações UNCISAL no DOE/AL

Este tutorial ensina como configurar e usar o script `monitor_uncisal_doeal.py` para monitorar nomeações da UNCISAL no Diário Oficial do Estado de Alagoas (DOE/AL) e receber notificações automáticas por Telegram ou e-mail.

---

## 1. Pré-requisitos

- **Python 3** instalado no computador.
- Acesso à internet.
- Conta no Telegram (opcional: conta de e-mail para notificações).

---

## 2. Instale as dependências

Abra o terminal (cmd ou PowerShell) e execute:

```sh
pip install requests pdfplumber
```

Se for usar e-mail, o módulo `email` já vem com o Python. Se precisar de SMTP seguro, use também:

```sh
pip install secure-smtplib
```

---

## 3. Configure o script

Abra o arquivo `monitor_uncisal_doeal.py` em um editor de texto e preencha as variáveis no topo do arquivo:

- **TELEGRAM_TOKEN**: Token do seu bot do Telegram.
- **TELEGRAM_CHAT_ID**: ID do chat para onde enviar as notificações.
- **EMAIL_FROM, EMAIL_TO, EMAIL_PASS, SMTP_SERVER, SMTP_PORT**: Dados do seu e-mail (se for usar e-mail).
- **KEYWORDS**: Palavras-chave que deseja monitorar (já estão preenchidas com as principais).

### Como obter o TOKEN e o CHAT_ID do Telegram

1. Crie um bot falando com o [@BotFather](https://t.me/BotFather) no Telegram e siga as instruções para obter o token.
2. Adicione o bot ao seu grupo ou envie uma mensagem para ele.
3. Para descobrir o chat_id, envie uma mensagem para o bot e acesse:
   - `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates`
   - O chat_id aparecerá na resposta JSON.

---

## 4. Execute o script manualmente

No terminal, navegue até a pasta onde está o script e execute:

```sh
python monitor_uncisal_doeal.py
```

O script irá:
- Baixar o PDF do DOE/AL do dia atual (ou anterior, se não disponível)
- Procurar as palavras-chave
- Enviar notificação se encontrar algo
- Salvar o PDF na pasta `pdfs_doeal`
- Registrar logs em `monitor_uncisal.log`

---

## 5. Agende para rodar automaticamente

### No Windows (Agendador de Tarefas):

1. Abra o **Agendador de Tarefas**.
2. Clique em **Criar Tarefa**.
3. Em **Ações**, clique em **Nova...** e escolha **Iniciar um programa**.
4. Em **Programa/script**, coloque o caminho do Python, por exemplo:
   - `C:\Users\SeuUsuario\AppData\Local\Programs\Python\Python39\python.exe`
5. Em **Adicionar argumentos**, coloque o caminho completo do script, por exemplo:
   - `"C:\Users\SeuUsuario\Desktop\PROJETO\ROBO\monitor_uncisal_doeal.py"`
6. Programe para rodar diariamente no horário desejado.

---

## 6. Resultados

- PDFs baixados ficam na pasta `pdfs_doeal`.
- Logs das execuções ficam em `monitor_uncisal.log`.
- Notificações chegam no Telegram ou e-mail, conforme configurado.

---

## 7. Dicas e suporte

- Para testar, altere as palavras-chave ou execute o script manualmente.
- Se precisar de ajuda para configurar o bot do Telegram ou o e-mail, consulte a documentação oficial ou peça suporte.
- O script pode ser adaptado para outros órgãos ou palavras-chave facilmente.

---

**Autor:** Pedro Vasconcelos    

**Última atualização:** `DATA_ATUAL` 