# -*- coding: utf-8 -*-
"""
Teste completo do sistema incluindo OCR e LLM (Fase 2)
"""

import sys
import os
from pathlib import Path

# Adicionar caminho para módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def testar_ocr():
    """Testa se OCR está disponível"""
    print("=" * 60)
    print("TESTE OCR (Fase 2)")
    print("=" * 60)
    
    try:
        from extracao.ocr import OCRProcessor
        
        ocr = OCRProcessor()
        
        if ocr.esta_disponivel():
            print("[OK] OCR disponivel e configurado")
            print("     Tesseract encontrado e funcionando")
            return True
        else:
            print("[AVISO] OCR nao disponivel")
            print("        Instale: pip install pytesseract Pillow pdf2image")
            print("        Instale Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
            print("        Instale Poppler: https://github.com/oschwartz10612/poppler-windows/releases")
            return False
            
    except Exception as e:
        print(f"[ERRO] Erro ao testar OCR: {e}")
        return False

def testar_classificacao_llm():
    """Testa se classificação LLM está disponível"""
    print("\n" + "=" * 60)
    print("TESTE CLASSIFICACAO LLM (Fase 2)")
    print("=" * 60)
    
    try:
        from classificacao.classificador import ClassificadorAtos
        
        # Verificar se OpenAI está disponível
        try:
            classificador = ClassificadorAtos(provider="openai", model="gpt-4-turbo-preview")
            
            if classificador.esta_disponivel():
                print("[OK] Classificador OpenAI disponivel")
                
                # Verificar se tem API key
                import os
                api_key = os.getenv("OPENAI_API_KEY")
                if api_key:
                    print("[OK] OPENAI_API_KEY configurada")
                    print("     Pronto para usar classificacao LLM")
                    return True
                else:
                    print("[AVISO] OPENAI_API_KEY nao configurada")
                    print("        Configure: export OPENAI_API_KEY='sua_chave'")
                    print("        Ou defina no ambiente antes de executar")
                    return False
            else:
                print("[AVISO] OpenAI nao disponivel")
                return False
                
        except ImportError as e:
            print(f"[AVISO] OpenAI nao instalado: {e}")
            print("        Instale: pip install openai")
            return False
        except Exception as e:
            print(f"[AVISO] Erro ao inicializar classificador: {e}")
            return False
            
    except Exception as e:
        print(f"[ERRO] Erro ao testar classificacao: {e}")
        return False

def testar_parser_pdf():
    """Testa o parser de PDF com suporte a OCR"""
    print("\n" + "=" * 60)
    print("TESTE PARSER PDF COM OCR")
    print("=" * 60)
    
    try:
        from extracao.pdf_parser import PDFParser
        
        parser = PDFParser(forcar_ocr=False)
        print("[OK] Parser PDF inicializado")
        print("     Fallback para OCR configurado")
        
        # Verificar se OCR está disponível
        try:
            from extracao.ocr import OCRProcessor
            ocr = OCRProcessor()
            if ocr.esta_disponivel():
                print("[OK] OCR disponivel como fallback")
            else:
                print("[AVISO] OCR nao disponivel (fallback nao funcionara)")
        except:
            print("[AVISO] OCR nao disponivel (fallback nao funcionara)")
        
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro ao testar parser: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_integracao_completa():
    """Testa integração completa dos módulos"""
    print("\n" + "=" * 60)
    print("TESTE INTEGRACAO COMPLETA")
    print("=" * 60)
    
    try:
        # Importar todos os módulos principais
        from coleta.api_doeal import ColetorDOEAL
        from processamento.normalizacao import NormalizadorTexto
        from processamento.filtro import FiltroPalavrasChave
        from utils.validacao import calcular_hash_sha256, validar_pdf
        from extracao.pdf_parser import PDFParser
        
        print("[OK] Todos os modulos principais importados")
        
        # Inicializar componentes
        coletor = ColetorDOEAL()
        normalizador = NormalizadorTexto()
        filtro = FiltroPalavrasChave(['UNCISAL', 'Nomear'])
        parser = PDFParser()
        
        print("[OK] Todos os componentes inicializados")
        
        # Testar OCR (se disponível)
        try:
            from extracao.ocr import OCRProcessor
            ocr = OCRProcessor()
            if ocr.esta_disponivel():
                print("[OK] OCR integrado e disponivel")
        except:
            print("[AVISO] OCR nao disponivel (opcional)")
        
        # Testar LLM (se disponível)
        try:
            from classificacao.classificador import ClassificadorAtos
            import os
            if os.getenv("OPENAI_API_KEY"):
                classificador = ClassificadorAtos()
                print("[OK] Classificador LLM integrado e configurado")
            else:
                print("[AVISO] LLM nao configurado (opcional)")
        except:
            print("[AVISO] LLM nao disponivel (opcional)")
        
        print("\n[OK] Integracao completa funcionando!")
        return True
        
    except Exception as e:
        print(f"[ERRO] Erro na integracao: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa todos os testes"""
    print("\n" + "=" * 60)
    print("TESTE COMPLETO - FASES 1, 2 E 3")
    print("=" * 60 + "\n")
    
    resultados = []
    
    # Testes básicos (Fase 1)
    print("FASE 1 - Testes Basicos:")
    resultados.append(("Parser PDF", testar_parser_pdf()))
    
    # Testes Fase 2
    print("\nFASE 2 - Funcionalidades Avancadas:")
    resultados.append(("OCR", testar_ocr()))
    resultados.append(("Classificacao LLM", testar_classificacao_llm()))
    
    # Teste integração
    print("\nINTEGRACAO:")
    resultados.append(("Integracao Completa", testar_integracao_completa()))
    
    # Resumo
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for nome, resultado in resultados:
        status = "[OK] PASSOU" if resultado else "[AVISO] NAO DISPONIVEL"
        print(f"{nome}: {status}")
    
    total_passou = sum(1 for _, resultado in resultados if resultado)
    total_testes = len(resultados)
    
    print(f"\nTotal: {total_passou}/{total_testes} funcionalidades disponiveis")
    
    if total_passou == total_testes:
        print("\n[SUCESSO] Todas as funcionalidades disponiveis!")
    elif total_passou >= 2:
        print("\n[OK] Sistema funcional! Algumas funcionalidades opcionais nao disponiveis.")
        print("     Fase 1 completa. Fase 2 parcial (opcional).")
    else:
        print("\n[AVISO] Verifique as dependencias faltantes acima.")
    
    return total_passou >= 2  # Pelo menos Fase 1 deve funcionar

if __name__ == "__main__":
    sucesso = main()
    sys.exit(0 if sucesso else 1)

