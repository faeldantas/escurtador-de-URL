import random
import string
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

app = FastAPI(
    title="Encurtador de URLs",
    description="API para encurtar e redirecionar links - Projeto com Emanuel",
    version="1.0.0"
)

# Habilitando CORS para permitir que o frontend em JavaScript converse com a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# "Banco de dados" temporário na memória (dicionário Python)
# Formato: { "abc123": "https://google.com" }
db_urls: dict[str, str] = {}


class URLRequest(BaseModel):
    url: HttpUrl


def gerar_codigo_unico(tamanho: int = 6) -> str:
    """Gera um código aleatório de 6 caracteres (letras e números)."""
    caracteres = string.ascii_letters + string.digits
    while True:
        codigo = "".join(random.choices(caracteres, k=tamanho))
        if codigo not in db_urls:
            return codigo


@app.get("/")
def home():
    """Rota inicial para testar se a API está funcionando."""
    return {
        "status": "online",
        "mensagem": "API do Encurtador de URLs funcionando!",
        "total_urls_encurtadas": len(db_urls)
    }


@app.post("/shorten")
def encurtar_url(payload: URLRequest):
    """Recebe uma URL longa e gera um código curto."""
    url_original = str(payload.url)
    codigo = gerar_codigo_unico()
    db_urls[codigo] = url_original

    return {
        "codigo": codigo,
        "url_original": url_original,
        "url_encurtada": f"http://127.0.0.1:8000/{codigo}"
    }


@app.get("/{codigo}")
def redirecionar(codigo: str):
    """Busca o código no banco e redireciona para a URL original."""
    if codigo not in db_urls:
        raise HTTPException(status_code=404, detail="URL encurtada não encontrada.")
    
    url_destino = db_urls[codigo]
    return RedirectResponse(url=url_destino, status_code=307)
