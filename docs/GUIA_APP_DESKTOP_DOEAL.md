# 🖥️ GUIA DO APLICATIVO DESKTOP DOE/AL

## 📋 Visão Geral

O **Monitor DOE/AL - UNCISAL** é um aplicativo desktop com interface gráfica que permite monitorar o Diário Oficial do Estado de Alagoas (DOE/AL) de forma simples e intuitiva.

### ✨ Funcionalidades

- **🔍 Monitorar DOE/AL**: Executa o monitoramento completo
- **🧪 Testar IDs Futuros**: Testa IDs futuros do DOE/AL
- **📊 Analisar Período**: Analisa DOE/AL de um período específico
- **📋 Ver Histórico**: Mostra histórico de execuções
- **🗑️ Limpar**: Limpa a área de output

## 🚀 Instalação e Uso

### Opção 1: Executável (.exe)

1. **Compilar o aplicativo**:
   ```bash
   python compilar_app.py
   ```

2. **Criar atalho** (opcional):
   ```bash
   criar_atalho.bat
   ```

3. **Executar**:
   - Clique duas vezes no atalho da área de trabalho
   - Ou execute: `dist\Monitor_DOEAL_UNCISAL.exe`

### Opção 2: Executar diretamente

```bash
python app_doeal_desktop.py
```

## 🎯 Como Usar

### 1. Interface Principal

A interface é dividida em:

- **📅 Opções de Data**: Seletor de período no topo
- **Botões de ação**: Abaixo das opções de data
- **Barra de progresso**: Mostra o status da operação
- **Área de output**: Mostra logs e resultados
- **Barra de status**: Informações do estado atual

### 2. Seleção de Período

#### Opções disponíveis:

- **Hoje**: Analisa apenas o dia atual
- **Últimos 7 dias**: Analisa a semana passada
- **Últimos 30 dias**: Analisa o mês passado
- **Esta semana**: Analisa de segunda até hoje
- **Este mês**: Analisa do dia 1 até hoje
- **Personalizado**: Permite definir datas específicas

#### Como usar:

1. **Selecione o período** desejado (botões de rádio)
2. **Para personalizado**: Digite as datas no formato YYYY-MM-DD
3. **Clique em "Aplicar"** para confirmar
4. **Use "📊 Analisar Período"** para executar

### 3. Monitoramento

1. Clique em **"🔍 Monitorar DOE/AL"**
2. Aguarde a execução (barra de progresso animada)
3. Veja os resultados na área de texto
4. O notepad será aberto automaticamente com a notificação

### 4. Análise de Período

1. **Selecione o período** desejado
2. Clique em **"📊 Analisar Período"**
3. O sistema testará IDs sequenciais do período
4. Veja os resultados na área de output

### 5. Teste de IDs Futuros

1. Clique em **"🧪 Testar IDs Futuros"**
2. O sistema testará IDs sequenciais
3. Veja os resultados na área de output

### 6. Histórico

1. Clique em **"📋 Ver Histórico"**
2. Veja as últimas 5 execuções
3. Informações: data, PDF, número de nomeações

## 📁 Estrutura de Arquivos

```
ROBO/
├── app_doeal_desktop.py          # Aplicativo principal
├── compilar_app.py               # Script de compilação
├── criar_atalho.bat              # Criar atalho
├── monitor_doeal_notepad.py      # Script de monitoramento
├── testar_ids_futuros.py         # Script de teste de IDs
├── dist/                         # Pasta do executável
│   ├── Monitor_DOEAL_UNCISAL.exe # Executável
│   ├── README.txt                # Instruções
│   └── config.ini                # Configurações
└── GUIA_APP_DESKTOP_DOEAL.md    # Este guia
```

## ⚙️ Configurações

O arquivo `config.ini` permite personalizar:

```ini
[Monitoramento]
horario_padrao = 14:00
intervalo_verificacao = 60
ids_futuros_teste = 10

[Análise de Período]
range_ids_teste = 30
max_pdfs_por_periodo = 100

[Notificações]
abrir_notepad = True
salvar_notificacoes = True

[Logs]
nivel_log = INFO
manter_logs_dias = 30
```

## 🔧 Solução de Problemas

### Erro: "Script não encontrado"
- Verifique se `monitor_doeal_notepad.py` existe
- Execute `python compilar_app.py` novamente

### Erro: "Permissão negada"
- Execute como administrador
- Verifique se o antivírus não está bloqueando

### Erro: "Conexão falhou"
- Verifique a conexão com internet
- Tente novamente em alguns minutos

### Aplicativo não abre
- Verifique se o Python está instalado
- Execute: `python app_doeal_desktop.py`

### Erro de encoding
- O aplicativo agora usa `errors='ignore'` para evitar problemas de encoding
- Se persistir, verifique se os arquivos estão em UTF-8

## 📊 Logs e Resultados

### Arquivos gerados:

- **`nomeacoes_resultado.txt`**: Resultado do monitoramento
- **`notificacoes/`**: Pasta com notificações
- **`data/`**: Pasta com histórico de execuções
- **`pdfs_doeal/`**: PDFs baixados do DOE/AL
- **`analise_periodo_*.py`**: Scripts temporários de análise

### Formato do resultado:

```
=== MONITORAMENTO DOE/AL - UNCISAL ===
Data: 29/07/2025 14:30:00
PDF: https://diario.imprensaoficial.al.gov.br/...
Nomeações encontradas: 3

=== NOMEAÇÕES ENCONTRADAS ===
1. Nome: João Silva
   CPF: 123.456.789-00
   Cargo: Professor
   Unidade: UNCISAL
   Agência: Secretaria de Educação

2. Nome: Maria Santos
   CPF: 987.654.321-00
   Cargo: Coordenador
   Unidade: UNCISAL
   Agência: Secretaria de Saúde
```

### Formato da análise de período:

```
📊 Analisando período: 2025-07-20 até 2025-07-27
✅ ID 50885 encontrado: https://...
🔍 2 nomeação(ões) encontrada(s) no ID 50885
✅ ID 50887 encontrado: https://...
🔍 1 nomeação(ões) encontrada(s) no ID 50887

📋 RESUMO DA ANÁLISE
==================================================
Período: 2025-07-20 até 2025-07-27
PDFs baixados: 5
Nomeações encontradas: 8

🔍 NOMEAÇÕES ENCONTRADAS:
1. João Silva
   Contexto: UNCISAL nomeação João Silva...

2. Maria Santos
   Contexto: nomeação UNCISAL Maria Santos...
```

## 🎯 Vantagens do App Desktop

### ✅ Prós:
- **Interface gráfica intuitiva**
- **Executável standalone** (não precisa de Python)
- **Atalho na área de trabalho**
- **Logs visuais em tempo real**
- **Histórico de execuções**
- **Análise por período** (NOVO!)
- **Fácil de usar**

### ⚠️ Contras:
- **Tamanho maior** (inclui Python)
- **Compilação necessária**
- **Menos flexível** que scripts

## 🔄 Comparação com Outras Versões

| Versão | Interface | Instalação | Flexibilidade | Análise Período | Tamanho |
|--------|-----------|------------|---------------|-----------------|---------|
| **Desktop App** | Gráfica | Executável | Média | ✅ Sim | Grande |
| Script Python | Linha de comando | Python | Alta | ❌ Não | Pequeno |
| Agendamento | Automático | Batch | Baixa | ❌ Não | Mínimo |

## 🚀 Próximos Passos

1. **Teste o aplicativo**:
   ```bash
   python app_doeal_desktop.py
   ```

2. **Compile o executável**:
   ```bash
   python compilar_app.py
   ```

3. **Crie o atalho**:
   ```bash
   criar_atalho.bat
   ```

4. **Use o aplicativo**:
   - Clique no atalho da área de trabalho
   - Selecione o período desejado
   - Clique em "📊 Analisar Período" ou "🔍 Monitorar DOE/AL"
   - Veja os resultados

## 📞 Suporte

Em caso de problemas:

1. **Verifique os logs** na área de output
2. **Execute como administrador**
3. **Desative temporariamente o antivírus**
4. **Verifique a conexão com internet**
5. **Para análise de período**: Verifique se as datas estão no formato correto (YYYY-MM-DD)

---

**🎉 Pronto! Agora você tem um aplicativo desktop completo com análise por período para monitorar o DOE/AL!** 