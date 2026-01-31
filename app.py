import os
import sys
from pypdf import PdfReader
import google.generativeai as genai
from dotenv import load_dotenv

# Força o flush do print para aparecer no terminal do Mac imediatamente
def print_now(text):
    print(text)
    sys.stdout.flush()

# Garante que o load_dotenv encontre o arquivo no diretório do script
base_path = os.path.dirname(__file__)
load_dotenv(os.path.join(base_path, '.env'))

def extrair_texto_pdf(caminho_pdf):
    # Converte para caminho absoluto para evitar erro de 'Arquivo não encontrado'
    caminho_abs = os.path.join(base_path, caminho_pdf)
    
    if not os.path.exists(caminho_abs):
        return f"Erro: Arquivo {caminho_abs} não encontrado."
    
    try:
        reader = PdfReader(caminho_abs)
        texto = ""
        for page in reader.pages:
            texto += page.extract_text() or ""
        return texto
    except Exception as e:
        return f"Erro ao ler PDF: {str(e)}"

def iniciar():
    print_now("🤖 Iniciando chatbot...")
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print_now("❌ Erro: GOOGLE_API_KEY não encontrada no .env")
        return

    # Configuração da SDK
    genai.configure(api_key=api_key)
    # gemini-1.5-flash-latest é mais estável para chaves novas
    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    pdf_path = "inputs/guia_avancado_vlan_ospf.pdf"
    print_now(f"📄 Tentando ler manual em: {pdf_path}")
    contexto = extrair_texto_pdf(pdf_path)

    if "Erro:" in contexto:
        print_now(f"❌ {contexto}")
        return

    print_now("\n✅ Sistema pronto! O que o aluno do SENAI deseja saber hoje?")
    
    while True:
        try:
            pergunta = input("\nVocê: ").strip()
            
            if not pergunta:
                continue
                
            if pergunta.lower() in ['sair', 'exit', 'quit']: 
                print_now("Encerrando... Bons estudos!")
                break
            
            # Prompt estruturado para Redes Cisco
            prompt = (
                f"Você é um instrutor técnico de redes Cisco. "
                f"Responda à pergunta baseando-se no conteúdo abaixo.\n\n"
                f"CONTEÚDO DO GUIA:\n{contexto}\n\n"
                f"PERGUNTA DO ALUNO: {pergunta}"
            )
            
            print_now("🤖 Consultando IA...")
            response = model.generate_content(prompt)
            
            # O Gemini pode retornar campos vazios se houver bloqueio de segurança
            if response.text:
                print_now(f"\nChatbot: {response.text}")
            else:
                print_now("\nChatbot: Não consegui gerar uma resposta para isso.")
            
        except KeyboardInterrupt:
            print_now("\nInterrompido pelo usuário.")
            break
        except Exception as e:
            # Tratamento específico para o Erro 429 que você teve
            if "429" in str(e):
                print_now("❌ Erro: Limite de cota atingido. Aguarde 60 segundos.")
            else:
                print_now(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    iniciar()