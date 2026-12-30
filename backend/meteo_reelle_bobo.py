import json
import os
import urllib.error
import urllib.request
from datetime import datetime

# Charge IOT_API_KEY depuis backend/.env si présent (sans dépendance externe)
ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, encoding="utf-8") as f:
        for ligne in f:
            if "=" in ligne and not ligne.strip().startswith("#"):
                k, v = ligne.strip().split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

# Coordonnées réelles de l'exploitation de référence à Bobo-Dioulasso (Burkina Faso)
LATITUDE = 11.1771
LONGITUDE = -4.2979

URL_OPEN_METEO = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={LATITUDE}&longitude={LONGITUDE}"
    f"&current=temperature_2m,precipitation"
    f"&hourly=soil_moisture_0_to_1cm,soil_moisture_9_to_27cm"
    f"&forecast_days=1"
)

URL_API_FASTAPI = os.getenv("FASTAPI_MESURES_URL", "http://127.0.0.1:8000/iot/mesures")
CLE_API_IOT = os.getenv("IOT_API_KEY", "3ph-pacte-iot-secret-2026")


def convertir_humidite_relative(humidite_volumetrique_m3: float) -> float:
    """
    Convertit l'humidité volumétrique satellite (m3/m3) vers l'échelle relative du projet :
    0 % = Point de flétrissement (9 %), 100 % = Capacité au champ (21 %)
    """
    pct_vol = humidite_volumetrique_m3 * 100.0
    relatif = ((pct_vol - 9.0) / (21.0 - 9.0)) * 100.0
    return round(max(5.0, min(100.0, relatif)), 1)


def extraire_valeur_valide(liste: list, idx: int, defaut: float = 0.15) -> float:
    if idx < len(liste) and liste[idx] is not None:
        return float(liste[idx])
    for v in reversed(liste[: idx + 1]):
        if v is not None:
            return float(v)
    return defaut


def envoyer_mesure(id_capteur: int, valeur: float, etiquette: str):
    payload = json.dumps({"id_capteur": id_capteur, "valeur": valeur}).encode("utf-8")
    req = urllib.request.Request(
        URL_API_FASTAPI,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-API-Key": CLE_API_IOT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 201:
                print(f"  [OK] Capteur {id_capteur:02d} ({etiquette}) -> {valeur}")
    except urllib.error.HTTPError as e:
        print(f"  [ERREUR HTTP {e.code}] Capteur {id_capteur:02d} : {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"  [ERREUR CONNEXION] Capteur {id_capteur:02d} : {e}")


def synchroniser_meteo_reelle():
    print("Connexion à l'API météo réelle Open-Meteo (Bobo-Dioulasso)...")
    try:
        with urllib.request.urlopen(URL_OPEN_METEO, timeout=12) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERREUR OPEN-METEO] Impossible de récupérer la météo : {e}")
        return

    current = data["current"]
    temp_air = float(current["temperature_2m"]) if current.get("temperature_2m") is not None else 30.0
    pluie_mm = float(current["precipitation"]) if current.get("precipitation") is not None else 0.0

    heure_actuelle = current["time"][:13] + ":00"
    heures_hourly = data["hourly"]["time"]
    idx = heures_hourly.index(heure_actuelle) if heure_actuelle in heures_hourly else 0

    sol_surface_m3 = extraire_valeur_valide(data["hourly"]["soil_moisture_0_to_1cm"], idx, 0.15)
    sol_racine_m3 = extraire_valeur_valide(data["hourly"]["soil_moisture_9_to_27cm"], idx, 0.16)

    hum_surface = convertir_humidite_relative(sol_surface_m3)
    hum_racine = convertir_humidite_relative(sol_racine_m3)

    print(f"\nDonnées réelles relevées à Bobo-Dioulasso ({datetime.now().strftime('%d/%m/%Y %H:%M')}) :")
    print(f"  - Température air : {temp_air} °C")
    print(f"  - Précipitations  : {pluie_mm} mm")
    print(f"  - Sol 10 cm (rel) : {hum_surface} % (brut : {sol_surface_m3} m³/m³)")
    print(f"  - Sol 30 cm (rel) : {hum_racine} % (brut : {sol_racine_m3} m³/m³)\n")

    # Envoi vers les 3 parcelles actives (P1 Tomate, P2 Oignon, P3 Piment)
    parcelles = [
        ("Parcelle 1 - Tomates", 1, 2, 3, 5),
        ("Parcelle 2 - Oignons", 6, 7, 8, 10),
        ("Parcelle 3 - Piments", 11, 12, 13, 15),
    ]

    for nom_parcelle, id_sol10, id_sol30, id_air, id_pluie in parcelles:
        print(f"Envoi vers {nom_parcelle} :")
        envoyer_mesure(id_pluie, pluie_mm, "Pluviométrie mm")
        envoyer_mesure(id_sol10, hum_surface, "Sol Surface %")
        envoyer_mesure(id_sol30, hum_racine, "Sol Racine %")
        envoyer_mesure(id_air, temp_air, "Temp Air °C")

    print("\nSynchronisation terminée ! Vérifie les alertes et recommandations dans FastAPI / phpMyAdmin.")


if __name__ == "__main__":
    synchroniser_meteo_reelle()
