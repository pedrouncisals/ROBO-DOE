# Status - DOE-AL UNCISAL

## ✅ Feito
- Coleta API (`/apinova/api/editions`)
- Download PDF por ID
- Múltiplas edições/dia
- Extração (PDF + OCR)
- Normalização texto
- Filtro palavras-chave
- Classificação LLM
- Banco PostgreSQL
- Pipeline completo
- Scripts setup/teste

## ⚠️ Faltando
- [ ] Testar API real (validar JSON)
- [ ] Configurar chave LLM (`.env`)
- [x] Interface Desktop (PyQt5) ✅

## 🖥️ Opções de Interface

### Opção 1: Web Dashboard
**Stack**: React + FastAPI + TailwindCSS
- ✅ Acesso remoto
- ✅ Multi-usuário
- ✅ Responsivo
- ❌ Requer servidor

### Opção 2: Desktop App
**Stack**: PyQt/Tkinter + SQLAlchemy
- ✅ Offline
- ✅ Instalação simples
- ✅ Performance local
- ❌ Apenas Windows/Linux

### Opção 3: CLI + API REST
**Stack**: Click + FastAPI
- ✅ Leve/rápido
- ✅ Scripts automatizados
- ✅ Fácil deploy
- ❌ Sem interface gráfica

### Opção 4: Streamlit (Rápido)
**Stack**: Streamlit + Pandas
- ✅ Prototipo rápido
- ✅ Python puro
- ✅ Gráficos fácil
- ❌ Menos customizável

### Funcionalidades (qualquer opção)
- Lista atos (filtros)
- Busca texto
- Ver PDF
- Estatísticas
- Exportar CSV/JSON

---
**Atual**: Coleta API ✅ | **Próximo**: Dashboard

