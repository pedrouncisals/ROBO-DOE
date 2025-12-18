# 🚀 PLANO DE AÇÃO - MELHORIAS DO PROJETO ROBO

## 📋 Visão Geral

Este documento apresenta um plano de ação completo para implementar as melhorias identificadas na análise comparativa com o projeto ROBO 2.

**Objetivo:** Melhorar a qualidade, robustez e funcionalidades do sistema de monitoramento DOE/AL.

**Prazo Estimado:** 4-6 semanas (dependendo da disponibilidade)

---

## 🎯 FASE 1: MELHORIAS IMEDIATAS (Sem Dependências Externas)
**Prazo:** 1-2 semanas  
**Prioridade:** 🔴 ALTA

### ✅ Tarefa 1.1: Descoberta Automática de IDs via API
**Objetivo:** Eliminar necessidade de testar IDs manualmente

**Passos:**
1. ✅ Criar método `listar_edicoes_por_data()` baseado no ROBO 2
2. ✅ Integrar método no `monitor_doeal_automatico.py`
3. ✅ Adicionar tratamento de erros HTTP
4. ✅ Testar com datas conhecidas
5. ✅ Documentar uso

**Arquivos a modificar:**
- `scripts/principais/monitor_doeal_automatico.py`
- Criar: `scripts/coleta/api_doeal.py` (novo módulo)

**Código base:** `ROBO 2/src/coleta/doe_al.py` (linhas 43-147)

**Critérios de sucesso:**
- ✅ Sistema descobre IDs automaticamente para uma data
- ✅ Suporta múltiplas edições no mesmo dia
- ✅ Tratamento robusto de erros

---

### ✅ Tarefa 1.2: Validação de PDFs com Hash SHA-256
**Objetivo:** Evitar duplicatas e validar integridade

**Passos:**
1. ✅ Criar função `calcular_hash_sha256()` 
2. ✅ Validar assinatura PDF (`%PDF`)
3. ✅ Verificar duplicatas antes de baixar
4. ✅ Armazenar hash nos metadados
5. ✅ Adicionar hash aos logs

**Arquivos a modificar:**
- `scripts/principais/monitor_doeal_automatico.py`
- Criar: `scripts/utils/validacao.py` (novo módulo)

**Código base:** `ROBO 2/src/coleta/doe_al.py` (linhas 292-306)

**Critérios de sucesso:**
- ✅ PDFs duplicados são detectados
- ✅ Hash é calculado corretamente
- ✅ Validação de integridade funciona

---

### ✅ Tarefa 1.3: Normalização de Texto
**Objetivo:** Melhorar qualidade do texto extraído

**Passos:**
1. ✅ Copiar `normalizacao.py` do ROBO 2
2. ✅ Adaptar para estrutura atual do projeto
3. ✅ Integrar no pipeline de extração
4. ✅ Testar com PDFs conhecidos
5. ✅ Comparar resultados antes/depois

**Arquivos a criar:**
- `scripts/processamento/normalizacao.py` (novo)

**Código base:** `ROBO 2/src/processamento/normalizacao.py` (completo)

**Critérios de sucesso:**
- ✅ Texto normalizado tem menos ruído
- ✅ Quebras de linha corrigidas
- ✅ Espaços normalizados
- ✅ Linhas de ruído removidas

---

### ✅ Tarefa 1.4: Filtro Inteligente de Palavras-chave
**Objetivo:** Encontrar mais nomeações com contexto relevante

**Passos:**
1. ✅ Copiar `filtro.py` do ROBO 2
2. ✅ Adaptar para estrutura atual
3. ✅ Integrar no pipeline de busca
4. ✅ Adicionar expansão de contexto
5. ✅ Testar com PDFs conhecidos

**Arquivos a criar:**
- `scripts/processamento/filtro.py` (novo)

**Código base:** `ROBO 2/src/processamento/filtro.py` (completo)

**Critérios de sucesso:**
- ✅ Encontra mais trechos relevantes
- ✅ Expande contexto corretamente
- ✅ Divide texto em seções inteligentes

---

### ✅ Tarefa 1.5: Melhorar Tratamento de Erros
**Objetivo:** Sistema mais robusto e confiável

**Passos:**
1. ✅ Adicionar retry automático com backoff
2. ✅ Melhorar mensagens de erro
3. ✅ Adicionar logging detalhado
4. ✅ Tratar casos especiais (timeout, 404, etc.)
5. ✅ Documentar erros comuns

**Arquivos a modificar:**
- `scripts/principais/monitor_doeal_automatico.py`
- `scripts/utils/erros.py` (novo)

**Critérios de sucesso:**
- ✅ Sistema se recupera de erros temporários
- ✅ Logs informativos para debug
- ✅ Mensagens de erro claras

---

## 🎯 FASE 2: MELHORIAS COM DEPENDÊNCIAS OPCIONAIS
**Prazo:** 2-3 semanas  
**Prioridade:** 🟡 MÉDIA

### ⚠️ Tarefa 2.1: Suporte a OCR (Opcional)
**Objetivo:** Processar PDFs escaneados (imagens)

**Pré-requisitos:**
- Instalar Tesseract OCR
- Instalar Poppler (para pdf2image)
- Adicionar dependências ao `requirements.txt`

**Passos:**
1. ⚠️ Instalar Tesseract OCR no sistema
2. ⚠️ Copiar módulo `ocr.py` do ROBO 2
3. ⚠️ Adaptar para estrutura atual
4. ⚠️ Adicionar fallback automático no parser
5. ⚠️ Testar com PDFs escaneados
6. ⚠️ Configurar caminho do Tesseract no config.json

**Arquivos a criar:**
- `scripts/extracao/ocr.py` (novo)
- Modificar: `scripts/principais/monitor_doeal_automatico.py`

**Código base:** `ROBO 2/src/extracao/ocr.py`

**Dependências:**
```txt
pytesseract==0.3.10
Pillow==10.1.0
pdf2image==1.16.3
```

**Critérios de sucesso:**
- ✅ OCR funciona para PDFs escaneados
- ✅ Fallback automático quando PDF não tem texto
- ✅ Qualidade de extração aceitável

---

### ⚠️ Tarefa 2.2: Classificação com LLM (Opcional)
**Objetivo:** Classificação semântica e extração estruturada

**Pré-requisitos:**
- Chave de API OpenAI ou Anthropic
- Créditos disponíveis na API
- Configurar no `config.json`

**Passos:**
1. ⚠️ Obter chave de API (OpenAI ou Anthropic)
2. ⚠️ Copiar módulo `classificador.py` do ROBO 2
3. ⚠️ Adaptar para estrutura atual
4. ⚠️ Integrar no pipeline de classificação
5. ⚠️ Configurar prompt para português
6. ⚠️ Testar com nomeações conhecidas
7. ⚠️ Adicionar tratamento de erros de API

**Arquivos a criar:**
- `scripts/classificacao/classificador.py` (novo)
- Modificar: `config.json` (adicionar configurações LLM)

**Código base:** `ROBO 2/src/classificacao/classificador.py`

**Dependências:**
```txt
openai==1.3.5
# ou
anthropic==0.7.7
```

**Critérios de sucesso:**
- ✅ Classifica atos corretamente
- ✅ Extrai dados estruturados (nomes, cargos, datas)
- ✅ Tratamento de erros de API
- ✅ Custo controlado (limite de tokens)

**Nota:** Esta funcionalidade tem custo associado (API calls)

---

## 🎯 FASE 3: MELHORIAS ARQUITETURAIS (Opcional)
**Prazo:** 2-3 semanas  
**Prioridade:** 🟢 BAIXA

### 🔄 Tarefa 3.1: Reorganizar Estrutura de Pastas
**Objetivo:** Código mais organizado e manutenível

**Passos:**
1. 🔄 Criar estrutura modular:
   ```
   scripts/
   ├── coleta/
   │   └── api_doeal.py
   ├── extracao/
   │   ├── pdf_parser.py
   │   └── ocr.py
   ├── processamento/
   │   ├── normalizacao.py
   │   └── filtro.py
   ├── classificacao/
   │   └── classificador.py
   └── utils/
       ├── validacao.py
       └── erros.py
   ```
2. 🔄 Mover arquivos existentes
3. 🔄 Atualizar imports
4. 🔄 Testar tudo funciona
5. 🔄 Atualizar documentação

**Critérios de sucesso:**
- ✅ Estrutura organizada
- ✅ Imports funcionando
- ✅ Nenhuma funcionalidade quebrada

---

### 🔄 Tarefa 3.2: Adicionar Persistência em Banco de Dados
**Objetivo:** Histórico estruturado e consultas eficientes

**Pré-requisitos:**
- PostgreSQL ou SQLite instalado
- Configurar conexão

**Passos:**
1. 🔄 Escolher banco (SQLite para simplicidade ou PostgreSQL)
2. 🔄 Copiar modelos do ROBO 2
3. 🔄 Adaptar para estrutura atual
4. 🔄 Criar script de setup do banco
5. 🔄 Integrar no pipeline
6. 🔄 Criar scripts de consulta
7. 🔄 Migrar dados existentes (se houver)

**Arquivos a criar:**
- `scripts/persistencia/database.py` (novo)
- `scripts/persistencia/repositorio.py` (novo)
- `scripts/setup_db.py` (novo)

**Código base:** `ROBO 2/src/persistencia/database.py`

**Dependências:**
```txt
SQLAlchemy==2.0.23
psycopg2-binary==2.9.9  # Para PostgreSQL
# ou usar SQLite (built-in)
```

**Critérios de sucesso:**
- ✅ Banco de dados criado
- ✅ Dados persistidos corretamente
- ✅ Consultas funcionando
- ✅ Migração de dados concluída

---

### 🔄 Tarefa 3.3: Configuração via YAML
**Objetivo:** Configuração mais flexível

**Passos:**
1. 🔄 Criar `config/config.yaml`
2. 🔄 Manter `config.json` para compatibilidade
3. 🔄 Adicionar leitor de YAML
4. 🔄 Migrar configurações
5. 🔄 Documentar formato

**Arquivos a criar:**
- `config/config.yaml` (novo)
- Modificar: scripts que leem configuração

**Dependências:**
```txt
pyyaml==6.0.1
```

**Critérios de sucesso:**
- ✅ YAML funciona
- ✅ Compatibilidade com JSON mantida
- ✅ Configuração centralizada

---

## 📊 CRONOGRAMA RESUMIDO

| Fase | Tarefas | Prazo | Status |
|------|---------|-------|--------|
| **Fase 1** | 1.1 a 1.5 | Semana 1-2 | 🔴 Pendente |
| **Fase 2** | 2.1, 2.2 | Semana 3-4 | 🟡 Opcional |
| **Fase 3** | 3.1 a 3.3 | Semana 5-6 | 🟢 Opcional |

---

## 🛠️ CHECKLIST DE IMPLEMENTAÇÃO

### Preparação
- [ ] Ler análise comparativa completa
- [ ] Revisar código do ROBO 2
- [ ] Preparar ambiente de desenvolvimento
- [ ] Criar branch para melhorias

### Fase 1 - Melhorias Imediatas
- [ ] Tarefa 1.1: Descoberta automática de IDs
- [ ] Tarefa 1.2: Validação de PDFs
- [ ] Tarefa 1.3: Normalização de texto
- [ ] Tarefa 1.4: Filtro inteligente
- [ ] Tarefa 1.5: Tratamento de erros
- [ ] Testes integrados da Fase 1
- [ ] Documentação atualizada

### Fase 2 - Melhorias Opcionais
- [ ] Instalar dependências OCR (se escolher)
- [ ] Tarefa 2.1: Suporte a OCR
- [ ] Obter chave API LLM (se escolher)
- [ ] Tarefa 2.2: Classificação com LLM
- [ ] Testes integrados da Fase 2

### Fase 3 - Melhorias Arquiteturais
- [ ] Tarefa 3.1: Reorganizar estrutura
- [ ] Tarefa 3.2: Banco de dados (se escolher)
- [ ] Tarefa 3.3: Configuração YAML (se escolher)
- [ ] Testes finais completos
- [ ] Documentação final

---

## 📝 NOTAS IMPORTANTES

### Ordem de Implementação Recomendada:
1. **Sempre começar pela Fase 1** - traz benefícios imediatos sem dependências
2. **Fase 2 é opcional** - depende de necessidades específicas
3. **Fase 3 pode ser feita gradualmente** - não bloqueia outras melhorias

### Testes:
- ✅ Testar cada tarefa individualmente antes de integrar
- ✅ Manter testes com PDFs conhecidos
- ✅ Comparar resultados antes/depois
- ✅ Validar que funcionalidades existentes não quebram

### Documentação:
- ✅ Atualizar README.md após cada fase
- ✅ Documentar novas funcionalidades
- ✅ Criar guias de uso quando necessário
- ✅ Manter changelog

### Versionamento:
- ✅ Criar tags de versão após cada fase
- ✅ Commits descritivos
- ✅ Branch separada para melhorias

---

## 🚀 COMEÇAR AGORA

### Passo 1: Preparar Ambiente
```bash
# Criar branch para melhorias
git checkout -b melhorias-robo2

# Criar estrutura de pastas
mkdir -p scripts/coleta scripts/extracao scripts/processamento scripts/utils
```

### Passo 2: Implementar Primeira Tarefa
Começar pela **Tarefa 1.1: Descoberta Automática de IDs via API**

### Passo 3: Testar e Validar
Testar cada melhoria antes de prosseguir para a próxima.

---

## 📞 SUPORTE

Em caso de dúvidas durante implementação:
1. Consultar código do ROBO 2 como referência
2. Revisar análise comparativa
3. Testar com dados conhecidos
4. Verificar logs para debug

---

**Última atualização:** $(date)  
**Versão do Plano:** 1.0

