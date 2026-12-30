import json
import os
import urllib.error
import urllib.request
import warnings
import joblib
import numpy as np
from sqlalchemy.orm import Session
from .models import Capteur, Mesure, Parcelle

# Évite le spam UserWarning : le modèle de Yasmine a été entraîné avec un DataFrame pandas,
# alors que le backend lui passe un tableau NumPy dans le même ordre de colonnes.
warnings.filterwarnings("ignore", message="X does not have valid feature names")

# Chargement automatique du fichier backend/.env s'il existe
ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, encoding="utf-8") as f:
        for ligne in f:
            if "=" in ligne and not ligne.strip().startswith("#"):
                k, v = ligne.strip().split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

CHEMIN_MODELE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modele_irrigation.pkl")

# Clés API optionnelles (Gemini ou Groq). Si vides ou hors-ligne -> repli automatique FAO-56.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

try:
    modele_ia = joblib.load(CHEMIN_MODELE)
except Exception as e:
    print(f"[AVERTISSEMENT IA] Impossible de charger modele_irrigation.pkl : {e}")
    modele_ia = None

CODES_CULTURES = {
    "tomate": 0,
    "oignon": 1,
    "piment": 2,
}


def _derniere_valeur_capteur(db: Session, id_parcelle: int, types_capteur: list[str], defaut: float) -> float:
    mesure = (
        db.query(Mesure)
        .join(Capteur, Mesure.id_capteur == Capteur.id_capteur)
        .filter(Capteur.id_parcelle == id_parcelle, Capteur.type_capteur.in_(types_capteur))
        .order_by(Mesure.date_heure.desc(), Mesure.id_mesure.desc())
        .first()
    )
    return float(mesure.valeur) if mesure else defaut


def evaluer_risque_ia(db: Session, parcelle: Parcelle) -> dict:
    """
    Modèle 1 (Local) : Prédit le besoin d'irrigation via Random Forest (Farako-Bâ).
    """
    # Défaut à 75 % (au-dessus des seuils 60 % Tomate et 70 % Oignon/Piment)
    humidite = _derniere_valeur_capteur(db, parcelle.id_parcelle, ["Sol Surface", "Sol Racine"], 75.0)
    temp_air = _derniere_valeur_capteur(db, parcelle.id_parcelle, ["Temp Air"], 30.0)
    pluie = _derniere_valeur_capteur(db, parcelle.id_parcelle, ["Pluie", "Pluviométrie"], 0.0)
    contexte = {"humidite": humidite, "temp_air": temp_air, "pluie": pluie}

    if modele_ia is None:
        return {"classe": 0, "confiance": 0.0, "label": "Indisponible", "contexte": contexte}

    code_culture = CODES_CULTURES.get(parcelle.type_culture.strip().lower(), 0)
    features = np.array([[humidite, temp_air, pluie, code_culture]])
    classe_predite = int(modele_ia.predict(features)[0])
    probabilites = modele_ia.predict_proba(features)[0]
    confiance = round(float(np.max(probabilites)) * 100, 1)

    labels = {
        0: "État hydrique optimal",
        1: "Pré-alerte IA : risque de stress hydrique imminent",
        2: "Critique IA : déficit hydrique confirmé",
    }

    return {
        "classe": classe_predite,
        "confiance": confiance,
        "label": labels.get(classe_predite, "Inconnu"),
        "contexte": contexte,
    }


def _appeler_gemini(prompt: str, api_key: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 300},
    }).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _appeler_groq(prompt: str, api_key: str) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = json.dumps({
        "model": "llama-3.1-8b-instant",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
        "max_tokens": 120,
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def generer_conseil_agronomique_ia(
    parcelle: Parcelle,
    type_alerte: str,
    contexte: dict,
    action_fao_defaut: str,
    confiance_ia: float,
    forcer_hors_ligne: bool = False,
) -> tuple[str, str]:
    """
    Modèle 2 (Génératif) : Rédige un conseil agronomique personnalisé via Gemini ou Groq.
    Bascule automatiquement sur action_fao_defaut si hors-ligne, sans clé API, ou si forcer_hors_ligne=True.
    """
    msg_defaut = (
        f"[FAO-56 / Random Forest {confiance_ia}%] Alerte '{type_alerte}' sur {parcelle.type_culture} "
        f"(Sol : {contexte['humidite']}%, Air : {contexte['temp_air']}°C, Pluie : {contexte['pluie']} mm)."
    )
    action_defaut = action_fao_defaut[:250]

    if forcer_hors_ligne:
        return msg_defaut, action_defaut

    gemini_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY).strip()
    groq_key = os.getenv("GROQ_API_KEY", GROQ_API_KEY).strip()

    if not gemini_key and not groq_key:
        return msg_defaut, action_defaut

    prompt = (
        f"Tu es un ingénieur agronome à Bobo-Dioulasso (Burkina Faso). "
        f"Culture : {parcelle.type_culture} ({parcelle.nom}). Alerte : {type_alerte}. "
        f"Mesures actuelles : humidité du sol {contexte['humidite']}%, température air {contexte['temp_air']}°C, "
        f"pluie {contexte['pluie']} mm. Action technique de base : {action_fao_defaut}. "
        f"Rédige uniquement l'action pratique recommandée à l'agriculteur en français, "
        f"en 1 à 2 phrases très courtes (maximum 210 caractères au total), sans titre ni guillemets."
    )

    try:
        if gemini_key:
            conseil_llm = _appeler_gemini(prompt, gemini_key)
            source = "Gemini IA"
        else:
            conseil_llm = _appeler_groq(prompt, groq_key)
            source = "Groq Llama-3"

        conseil_propre = conseil_llm.replace("\n", " ").strip().strip('"')
        # Sécurité stricte : la colonne MySQL action_conseillee est limitée à 255 caractères
        action_finale = f"[{source}] {conseil_propre}"[:250]
        msg_final = (
            f"[{source} + Random Forest {confiance_ia}%] Diagnostic '{type_alerte}' sur {parcelle.type_culture} "
            f"(Sol : {contexte['humidite']}%, Air : {contexte['temp_air']}°C, Pluie : {contexte['pluie']} mm)."
        )
        return msg_final, action_finale

    except Exception as e:
        print(f"[REPLI HORS-LIGNE FAO-56] API LLM indisponible ({e}) -> utilisation de la recommandation locale.")
        return msg_defaut, action_defaut
