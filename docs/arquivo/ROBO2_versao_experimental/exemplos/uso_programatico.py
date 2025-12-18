"""
Exemplo de uso programático do sistema
"""

import sys
from pathlib import Path
from datetime import datetime, date, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from src.pipeline.executor import PipelineExecutor
from src.persistencia.database import DatabaseManager
from src.persistencia.repositorio import RepositorioAtos

load_dotenv()


def exemplo_executar_pipeline():
    """Exemplo: Executar pipeline para uma data específica"""
    print("Exemplo 1: Executar pipeline")
    print("-" * 40)
    
    executor = PipelineExecutor()
    
    # Processar diário de hoje
    sucesso = executor.executar()
    
    if sucesso:
        print("✓ Pipeline executado com sucesso")
    else:
        print("✗ Falha na execução do pipeline")
    
    # Processar diário de uma data específica
    data_especifica = datetime(2024, 1, 15)
    sucesso = executor.executar(data_especifica)
    
    print(f"Processamento para {data_especifica.date()}: {'✓ Sucesso' if sucesso else '✗ Falhou'}")


def exemplo_consultar_atos():
    """Exemplo: Consultar atos armazenados"""
    print("\nExemplo 2: Consultar atos")
    print("-" * 40)
    
    db_manager = DatabaseManager()
    sessao = db_manager.obter_sessao()
    repositorio = RepositorioAtos(sessao)
    
    try:
        # Listar últimos 10 atos
        atos = repositorio.listar_atos(limite=10)
        print(f"\nÚltimos {len(atos)} atos:")
        
        for ato in atos:
            print(f"\n- {ato.tipo_ato}")
            if ato.numero_ato:
                print(f"  Número: {ato.numero_ato}")
            if ato.data_publicacao:
                print(f"  Data: {ato.data_publicacao}")
            if ato.pessoas:
                pessoas = ", ".join([p.nome for p in ato.pessoas])
                print(f"  Pessoas: {pessoas}")
        
        # Filtrar por tipo
        print("\n\nAtos de nomeação:")
        nomeacoes = repositorio.listar_atos(tipo_ato="Nomeação", limite=5)
        for ato in nomeacoes:
            print(f"- {ato.numero_ato or 'N/A'} - {ato.data_publicacao}")
        
        # Filtrar por período
        data_inicio = date.today() - timedelta(days=30)
        print(f"\n\nAtos dos últimos 30 dias:")
        atos_recentes = repositorio.listar_atos(data_inicio=data_inicio)
        print(f"Total: {len(atos_recentes)} atos")
        
        # Estatísticas
        print("\n\nEstatísticas:")
        contagem = repositorio.contar_atos_por_tipo()
        for tipo, count in sorted(contagem.items(), key=lambda x: x[1], reverse=True):
            print(f"  {tipo}: {count}")
        
    finally:
        sessao.close()


def exemplo_processar_pdf_manual():
    """Exemplo: Processar um PDF específico manualmente"""
    print("\nExemplo 3: Processar PDF manual")
    print("-" * 40)
    
    from src.extracao.pdf_parser import PDFParser
    from src.processamento.normalizacao import NormalizadorTexto
    from src.processamento.filtro import FiltroPalavrasChave
    from src.classificacao.classificador import ClassificadorAtos
    import os
    
    # Caminho do PDF (ajustar conforme necessário)
    caminho_pdf = "data/pdfs/doe-al_2024-01-15.pdf"
    
    if not Path(caminho_pdf).exists():
        print(f"PDF não encontrado: {caminho_pdf}")
        return
    
    # Extrair texto
    parser = PDFParser()
    texto = parser.extrair_texto(caminho_pdf)
    
    if not texto:
        print("Falha na extração de texto")
        return
    
    print(f"Texto extraído: {len(texto)} caracteres")
    
    # Normalizar
    normalizador = NormalizadorTexto()
    texto_normalizado = normalizador.normalizar(texto)
    print(f"Texto normalizado: {len(texto_normalizado)} caracteres")
    
    # Filtrar
    palavras_chave = ["UNCISAL", "Universidade Estadual de Ciências da Saúde"]
    filtro = FiltroPalavrasChave(palavras_chave)
    trechos = filtro.filtrar_trechos(texto_normalizado)
    
    print(f"Trechos encontrados: {len(trechos)}")
    
    # Classificar (requer chave de API configurada)
    provider = os.getenv("LLM_PROVIDER", "openai")
    model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
    
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
    elif provider == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY")
    else:
        api_key = None
    
    if api_key:
        classificador = ClassificadorAtos(provider=provider, model=model, api_key=api_key)
        categorias = ["Nomeação", "Exoneração", "Designação", "Lei", "Decreto", "Portaria", "Edital", "Reajuste / Subsídio / Remuneração", "Outros"]
        
        for trecho, palavra_chave in trechos[:3]:  # Processar apenas 3 primeiros
            resultado = classificador.classificar(trecho, categorias)
            if resultado:
                print(f"\nTipo: {resultado.get('tipo_ato')}")
                print(f"Resumo: {resultado.get('resumo', 'N/A')[:100]}...")
    else:
        print("Chave de API não configurada - pulando classificação")


if __name__ == "__main__":
    print("=" * 60)
    print("EXEMPLOS DE USO DO SISTEMA")
    print("=" * 60)
    
    # Descomentar o exemplo desejado:
    
    # exemplo_executar_pipeline()
    # exemplo_consultar_atos()
    # exemplo_processar_pdf_manual()
    
    print("\nDescomente o exemplo desejado no código para executar.")

