"""API de test pour la Personne 2 (a remplacer par l'API de la Personne 1).

Installation : pip install fastapi uvicorn
Lancement    : uvicorn api_test:app --host 0.0.0.0 --port 8000
Verification : ouvrir http://localhost:8000/iot/mesures
"""
from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="API de test irrigation")
mesures: list[dict] = []


class Mesure(BaseModel):
    id_capteur: int = Field(ge=1, le=4)
    valeur: float


@app.post("/iot/mesures", status_code=201)
def recevoir(mesure: Mesure):
    ligne = {"recu_le": datetime.now().isoformat(timespec="seconds"), **mesure.model_dump()}
    mesures.append(ligne)
    del mesures[:-200]  # garder les 200 dernieres
    print("Recu :", ligne, flush=True)
    return ligne


@app.get("/iot/mesures")
def lister():
    return mesures
