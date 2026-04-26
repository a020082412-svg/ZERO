from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from zero_core import ZeroSystem

app = FastAPI()
zero = ZeroSystem()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/analizar/{item}")
def analizar(item: str):
    return zero.analizar_albion(item)