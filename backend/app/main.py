from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, exploitation, mesures

app = FastAPI(
    title="API Projet 3pH - Agriculture de Précision",
    description="Backend de supervision IoT pour l'exploitation pilote de Bobo-Dioulasso",
    version="1.0.0"
)

ORIGINES_AUTORISEES = [
    "http://localhost:5173",   # Vite / Bolt.new en local
    "http://127.0.0.1:5173",
    "http://localhost:5500",   # Live Server (VS Code)
    "http://127.0.0.1:5500",
    "http://localhost:3000",   # Port dev alternatif
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINES_AUTORISEES,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(exploitation.router)
app.include_router(mesures.router)


@app.get("/")
def root():
    return {"status": "online", "projet": "3pH", "site": "Bobo-Dioulasso"}
