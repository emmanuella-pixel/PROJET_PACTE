from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Capteur, Mesure, Parcelle, SeuilCulture, Alerte, Recommandation, Utilisateur
from ..schemas import (
    MesureCreate, MesureOut,
    AlerteOut, AlerteUpdate,
    RecommandationOut, RecommandationUpdate
)
from ..security import get_current_user

router = APIRouter(prefix="/iot", tags=["Mesures IoT, Alertes & Recommandations"])


@router.post("/mesures", response_model=MesureOut, status_code=status.HTTP_201_CREATED)
def enregistrer_mesure(mesure_in: MesureCreate, db: Session = Depends(get_db)):
    capteur = db.query(Capteur).filter(Capteur.id_capteur == mesure_in.id_capteur).first()
    if not capteur:
        raise HTTPException(status_code=404, detail="Capteur introuvable.")

    nouvelle_mesure = Mesure(id_capteur=mesure_in.id_capteur, valeur=mesure_in.valeur)
    db.add(nouvelle_mesure)

    parcelle = db.query(Parcelle).filter(Parcelle.id_parcelle == capteur.id_parcelle).first()
    seuil = db.query(SeuilCulture).filter(SeuilCulture.id_seuil == parcelle.id_seuil).first()

    if seuil:
        # Cas A : Déficit hydrique -> calcul dynamique de la durée d'irrigation
        if capteur.type_capteur in ["Sol Surface", "Sol Racine"] and mesure_in.valeur < seuil.seuil_humidite_min:
            deficit_pct = round(seuil.seuil_humidite_min - mesure_in.valeur, 1)
            duree_minutes = max(10, min(60, round(deficit_pct * 15)))

            alerte = Alerte(
                type_alerte="Sol Trop Sec",
                message=(
                    f"[{capteur.type_capteur}] Humidité critique ({mesure_in.valeur}%) sur {parcelle.nom} "
                    f"(seuil min : {seuil.seuil_humidite_min}%, déficit : -{deficit_pct}%)."
                ),
                statut="Non lue",
                id_parcelle=parcelle.id_parcelle
            )
            recommandation = Recommandation(
                message=f"Déficit hydrique de {deficit_pct}% détecté sur la culture de {parcelle.type_culture}.",
                action_conseillee=f"Déclencher l'irrigation goutte-à-goutte pendant {duree_minutes} minutes.",
                statut="Émise",
                id_parcelle=parcelle.id_parcelle
            )
            db.add(alerte)
            db.add(recommandation)

        # Cas B : Stress thermique -> alerte forte chaleur
        elif capteur.type_capteur == "Temp Air" and mesure_in.valeur > seuil.seuil_temp_max:
            alerte = Alerte(
                type_alerte="Forte Chaleur",
                message=f"Température élevée ({mesure_in.valeur}°C) sur {parcelle.nom} (seuil max : {seuil.seuil_temp_max}°C).",
                statut="Non lue",
                id_parcelle=parcelle.id_parcelle
            )
            recommandation = Recommandation(
                message=f"Risque de stress thermique sur {parcelle.type_culture}.",
                action_conseillee="Programmer un arrosage léger en fin de journée pour limiter l'évapotranspiration.",
                statut="Émise",
                id_parcelle=parcelle.id_parcelle
            )
            db.add(alerte)
            db.add(recommandation)

    db.commit()
    db.refresh(nouvelle_mesure)
    return nouvelle_mesure


@router.get("/mesures/{id_capteur}", response_model=List[MesureOut])
def historique_mesures_capteur(
    id_capteur: int,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    return (
        db.query(Mesure)
        .filter(Mesure.id_capteur == id_capteur)
        .order_by(Mesure.date_heure.desc())
        .limit(limit)
        .all()
    )


@router.get("/alertes", response_model=List[AlerteOut])
def lister_alertes(
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    return db.query(Alerte).order_by(Alerte.date_heure.desc()).all()


@router.patch("/alertes/{id_alerte}", response_model=AlerteOut)
def changer_statut_alerte(
    id_alerte: int,
    maj: AlerteUpdate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    if maj.statut not in ["Non lue", "Lue", "Traitée"]:
        raise HTTPException(status_code=400, detail="Statut d'alerte invalide.")

    alerte = db.query(Alerte).filter(Alerte.id_alerte == id_alerte).first()
    if not alerte:
        raise HTTPException(status_code=404, detail="Alerte introuvable.")

    alerte.statut = maj.statut
    db.commit()
    db.refresh(alerte)
    return alerte


@router.get("/recommandations", response_model=List[RecommandationOut])
def lister_recommandations(
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    return db.query(Recommandation).order_by(Recommandation.date_heure.desc()).all()


@router.patch("/recommandations/{id_recommandation}", response_model=RecommandationOut)
def changer_statut_recommandation(
    id_recommandation: int,
    maj: RecommandationUpdate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    if maj.statut not in ["Émise", "Appliquée", "Ignorée"]:
        raise HTTPException(status_code=400, detail="Statut de recommandation invalide.")

    recommandation = db.query(Recommandation).filter(Recommandation.id_recommandation == id_recommandation).first()
    if not recommandation:
        raise HTTPException(status_code=404, detail="Recommandation introuvable.")

    recommandation.statut = maj.statut
    db.commit()
    db.refresh(recommandation)
    return recommandation


@router.get("/synthese-hydrique")
def bilan_hydrique_global(
    tarif_m3_fcfa: float = 250.0,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    total_litres = (
        db.query(func.coalesce(func.sum(Mesure.valeur), 0.0))
        .join(Capteur, Mesure.id_capteur == Capteur.id_capteur)
        .filter(Capteur.type_capteur == "Débitmètre")
        .scalar()
    )
    volume_m3 = round(total_litres / 1000.0, 3)
    cout_fcfa = round(volume_m3 * tarif_m3_fcfa, 2)
    alertes_non_lues = db.query(Alerte).filter(Alerte.statut == "Non lue").count()

    return {
        "volume_eau_litres": round(total_litres, 2),
        "volume_eau_m3": volume_m3,
        "cout_estime_fcfa": cout_fcfa,
        "alertes_non_lues": alertes_non_lues
    }