r"""
Synchronise les seuils FAO-56 (cultures.py : 60% / 70%) et charge 30 jours
d'historique Farako-Bâ depuis origin/Simulation_2e_version sans pandas.
Usage (depuis la racine PROJET_PACTE) :
    .\backend\venv\Scripts\python.exe backend\seed_farako_ba.py
"""
import csv
import io
import os
import subprocess
import sys
from datetime import datetime, timedelta
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Capteur, Mesure, Parcelle, SeuilCulture

SEUILS_CIBLES = {
    "tomate": (60.0, 36.0),
    "oignon": (70.0, 35.0),
    "piment": (70.0, 35.0),
}

GIT_CSV_REF = "origin/Simulation_2e_version:donnees_simulation_preparees.csv"


def normaliser_culture(nom: str) -> str:
    val = (nom or "").strip().lower()
    for base in ("tomate", "oignon", "piment"):
        if val.startswith(base):
            return base
    return val


def superficie_en_m2(val: float) -> float:
    """Convertit en m² si la valeur stockée semble être en hectares (< 10)."""
    return val * 10_000.0 if val < 10 else val


def to_float(val, defaut: float = 0.0) -> float:
    if val is None:
        return defaut
    texte = str(val).strip().replace(",", ".")
    if not texte or texte.lower() == "nan":
        return defaut
    try:
        return float(texte)
    except ValueError:
        return defaut


def detecter_colonne_irrigation(colonnes: list[str]) -> Optional[str]:
    if "Irrigation nette (mm)" in colonnes:
        return "Irrigation nette (mm)"
    for col in colonnes:
        cl = col.lower()
        if "irrigation" in cl and "mm" in cl:
            return col
    for col in colonnes:
        if "irrigation" in col.lower():
            return col
    return None


def charger_csv_git() -> tuple[list[str], list[dict]]:
    try:
        raw = subprocess.check_output(
            ["git", "show", GIT_CSV_REF],
            stderr=subprocess.PIPE,
        ).decode("utf-8-sig")
    except subprocess.CalledProcessError as e:
        detail = e.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"Impossible de lire {GIT_CSV_REF}. Vérifie que le dépôt est bien fetché. Détail : {detail}"
        ) from e

    reader = csv.DictReader(io.StringIO(raw))
    colonnes = list(reader.fieldnames or [])
    lignes = list(reader)
    return colonnes, lignes


def main():
    colonnes, lignes = charger_csv_git()
    col_irrig = detecter_colonne_irrigation(colonnes)
    if col_irrig:
        print(f"[CSV] {len(lignes)} lignes lues — colonne irrigation détectée : '{col_irrig}'")
    else:
        print(f"[AVERTISSEMENT] Aucune colonne d'irrigation trouvée parmi : {colonnes}")
        print("[AVERTISSEMENT] Les valeurs du Débitmètre seront initialisées à 0.0 L.")

    db = SessionLocal()
    try:
        # 1. Alignement des seuils MySQL sur cultures.py (Yasmine)
        seuils_maj = 0
        for seuil in db.query(SeuilCulture).all():
            cle = normaliser_culture(seuil.type_culture)
            if cle in SEUILS_CIBLES:
                h_min, t_max = SEUILS_CIBLES[cle]
                seuil.seuil_humidite_min = h_min
                seuil.seuil_temp_max = t_max
                seuils_maj += 1
                print(f"[SEUIL] {seuil.type_culture} -> humidité min {h_min}%, temp max {t_max}°C")
        db.commit()
        if seuils_maj == 0:
            print("[AVERTISSEMENT] Aucune ligne SeuilCulture ne correspond à tomate/oignon/piment.")

        # 2. Indexation des parcelles et des 15 capteurs
        parcelles = {}
        for p in db.query(Parcelle).order_by(Parcelle.id_parcelle.asc()).all():
            cle = normaliser_culture(p.type_culture)
            parcelles.setdefault(cle, p)

        capteurs_par_parcelle: dict[int, dict[str, int]] = {}
        for c in db.query(Capteur).order_by(Capteur.id_capteur.asc()).all():
            capteurs_par_parcelle.setdefault(c.id_parcelle, {})[c.type_capteur] = c.id_capteur

        for cle, p in parcelles.items():
            surface_calc = superficie_en_m2(p.superficie)
            print(
                f"[PARCELLE] {p.nom} ({cle}) — superficie BDD={p.superficie} "
                f"(calcul débitmètre appliqué sur {surface_calc:.0f} m²)"
            )

        # 3. Sélection des 30 dernières dates du CSV Farako-Bâ
        dates = sorted({row["Date"] for row in lignes if row.get("Date")})[-30:]
        if not dates:
            raise RuntimeError("Aucune date exploitable dans donnees_simulation_preparees.csv.")

        aujourd_hui = datetime.now().date()
        mapping_dates = {
            d: aujourd_hui - timedelta(days=len(dates) - 1 - i)
            for i, d in enumerate(dates)
        }

        ajoutes = 0
        mis_a_jour = 0
        ignores = 0
        for row in lignes:
            d_src = row.get("Date")
            if d_src not in mapping_dates:
                continue
            culture = normaliser_culture(row.get("Culture", ""))
            parcelle = parcelles.get(culture)
            if not parcelle:
                continue

            cmap = capteurs_par_parcelle.get(parcelle.id_parcelle, {})
            ts = datetime.combine(mapping_dates[d_src], datetime.min.time()).replace(hour=8, minute=0)

            h_surf = round(max(0.0, min(100.0, to_float(row.get("humidite_sol"), 75.0))), 1)
            h_rac = round(min(100.0, h_surf + 3.0), 1)
            t_air = round(to_float(row.get("AirTemp_Avg-degC"), 30.0), 1)
            pluie = round(max(0.0, to_float(row.get("Rainfall-mm"), 0.0)), 1)
            irrig_mm = max(0.0, to_float(row.get(col_irrig), 0.0)) if col_irrig else 0.0
            litres_irrig = round(irrig_mm * superficie_en_m2(parcelle.superficie), 1)

            valeurs = [
                ("Sol Surface", h_surf),
                ("Sol Racine", h_rac),
                ("Temp Air", t_air),
                ("Pluie", pluie),
                ("Pluviométrie", pluie),
                ("Débitmètre", litres_irrig),
            ]
            for type_cap, val in valeurs:
                id_cap = cmap.get(type_cap)
                if not id_cap:
                    continue
                existe = (
                    db.query(Mesure)
                    .filter(Mesure.id_capteur == id_cap, Mesure.date_heure == ts)
                    .first()
                )
                if existe:
                    if type_cap == "Débitmètre" and round(float(existe.valeur), 1) != litres_irrig:
                        existe.valeur = litres_irrig
                        mis_a_jour += 1
                    else:
                        ignores += 1
                    continue
                db.add(Mesure(id_capteur=id_cap, valeur=val, date_heure=ts))
                ajoutes += 1

        db.commit()
        print(
            f"[OK] Historique {len(dates)} jours chargé : {ajoutes} mesures ajoutées "
            f"({mis_a_jour} mises à jour, {ignores} inchangées)."
        )
        print(f"[INFO] Période couverte : {mapping_dates[dates[0]]} -> {mapping_dates[dates[-1]]}")
    finally:
        db.close()


if __name__ == "__main__":
    main()