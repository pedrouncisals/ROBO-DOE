# CHECKLIST - O QUE FALTA PARA TESTAR

## ❌ PROBLEMAS ENCONTRADOS

### 1. PostgreSQL NÃO ESTÁ RODANDO
**Erro**: Connection refused na porta 5432

**SOLUÇÃO**:
```powershell
# Verificar se PostgreSQL está instalado
Get-Service -Name postgresql*

# Se não estiver rodando, iniciar:
# Opção 1: Via Services (Windows)
# - Abrir "Services" (Win+R -> services.msc)
# - Procurar "postgresql" 
# - Clicar em "Start"

# Opção 2: Via linha de comando
net start postgresql-x64-XX  # (XX = versão)
```

### 2. BANCO DE DADOS NÃO CRIADO
**Precisa criar**: `doe_al_uncisal`

**SOLUÇÃO**:
```powershell
# Conectar ao PostgreSQL
psql -U postgres

# Criar banco
CREATE DATABASE doe_al_uncisal;

# Sair
\q
```

### 3. ARQUIVO .env PRECISA SER CONFIGURADO
**Precisa editar**: `.env` com suas credenciais

**SOLUÇÃO**:
```powershell
# Editar .env e preencher:
DB_HOST=localhost
DB_PORT=5432
DB_NAME=doe_al_uncisal
DB_USER=postgres
DB_PASSWORD=SUA_SENHA_AQUI
```

### 4. TABELAS NÃO CRIADAS
**Precisa executar**: `setup_db.py`

**SOLUÇÃO**:
```powershell
python scripts/setup_db.py
```

---

## ✅ CHECKLIST RÁPIDO

- [ ] PostgreSQL instalado?
- [ ] PostgreSQL rodando? (porta 5432)
- [ ] Banco `doe_al_uncisal` criado?
- [ ] Arquivo `.env` configurado com senha?
- [ ] Tabelas criadas? (`python scripts/setup_db.py`)
- [ ] Aplicação executada? (`python scripts/run_desktop.py`)

---

## 🚀 TESTE RÁPIDO

Execute este comando para verificar tudo:

```powershell
# 1. Verificar PostgreSQL
Get-Service -Name postgresql*

# 2. Testar conexão
python scripts/testar_imports.py

# 3. Criar banco (se não existir)
python scripts/setup_db.py

# 4. Executar aplicação
python scripts/run_desktop.py
```

---

## 📝 SE NÃO TEM POSTGRESQL INSTALADO

**Baixar**: https://www.postgresql.org/download/windows/

**Ou usar Docker**:
```powershell
docker run --name postgres-doeal -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres
```

---

**RESUMO**: Falta PostgreSQL rodando + banco criado + .env configurado

