from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# COLE A SUA CHAVE DE API AQUI (entre as aspas)
# ---------------------------------------------------------
import os
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

modelo = genai.GenerativeModel('gemini-2.5-flash')

class Intencao(BaseModel):
    texto: str

@app.post("/gerar-tarefas")
def gerar_tarefas(intencao: Intencao):
    print(f"Processando a vibe: {intencao.texto}")
    
    prompt = f"""
    Você é um Tech Lead Assistente de uma ferramenta chamada VibeTasks.
    O usuário vai te passar uma intenção (a "vibe" do que ele quer codar).
    Sua missão é quebrar essa intenção em exatamente 3 a 5 pequenas tarefas técnicas acionáveis.
    
    Para cada tarefa, forneça:
    - Um título claro.
    - Uma 'descricao' bem curta (máximo 2 linhas) do que precisa ser feito.
    - Uma tecnologia ou biblioteca sugerida.
    - Uma estimativa de 'pontos' de esforço (use a sequência: 1, 2, 3, 5, 8 ou 13).
    
    A intenção do usuário é: "{intencao.texto}"
    
    Responda APENAS com um objeto JSON válido neste formato exato, sem adicionar marcações de código ou crases:
    {{
        "tarefas": [
            {{
                "id": 1, 
                "titulo": "Nome da tarefa", 
                "descricao": "Descrição curta e direta do passo a passo técnico.",
                "status": "Para fazer", 
                "tecnologia": "React",
                "pontos": 5
            }}
        ]
    }}
    """
    
    try:
        resposta_ia = modelo.generate_content(prompt)
        texto_limpo = resposta_ia.text.replace('```json', '').replace('```', '').strip()
        dados_gerados = json.loads(texto_limpo)
        return dados_gerados
        
    except Exception as e:
        print(f"Erro detalhado na IA: {e}")
        return {"tarefas": [{"id": 1, "titulo": f"Erro interno: {e}", "descricao": "Falha na geração.", "status": "Para fazer", "tecnologia": "Erro", "pontos": 0}]}