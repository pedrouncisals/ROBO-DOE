# Interface Desktop - DOE-AL UNCISAL

## Executar

```bash
python scripts/run_desktop.py
```

## Funcionalidades

### Tab 1: Atos
- Lista todos os atos com filtros
- Filtros: data início/fim, tipo de ato
- Duplo clique para ver detalhes
- Exportar para CSV

### Tab 2: Estatísticas
- Contagem de atos por tipo
- Percentuais
- Total geral

### Tab 3: Busca
- Busca texto em resumos e trechos
- Resultados em HTML formatado

## Requisitos

- PyQt5 instalado (`pip install PyQt5`)
- Banco de dados configurado (`.env`)
- PostgreSQL rodando

