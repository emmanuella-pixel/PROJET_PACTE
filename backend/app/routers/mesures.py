from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from ..ai_service import evaluer_risque_ia, generer_conseil_agronomique_ia

from ..database import get_db
from ..models import Capteur, Mesure, Parcelle, SeuilCulture, Alerte, Recommandation, Utilisateur
from ..schemas import (
    MesureCreate, MesureOut,
    AlerteOut, AlerteUpdate,
    RecommandationOut, RecommandationUpdate
)
from ..security import get_current_user, verifier_cle_api_iot
from ..ai_service import evaluer_risque_ia  # <-- Nouvel import IA

router = APIRouter(prefix="/iot", tags=["Mesures IoT, Alertes & Recommandations"])


def ajouter_alerte_sans_doublon(
    db: Session,
    parcelle: Parcelle,
    type_alerte: str,
    msg_alerte: str,
    action_fao_defaut: str,
    prediction_ia: dict,
):
    limite_temps = datetime.now() - timedelta(minutes=10)
    alerte_existante = (
        db.query(Alerte)
        .filter(
            Alerte.id_parcelle == parcelle.id_parcelle,
            Alerte.type_alerte == type_alerte,
            Alerte.statut == "Non lue",
            Alerte.date_heure >= limite_temps,
        )
        .first()
    )

    if not alerte_existante:
        msg_reco, action_reco = generer_conseil_agronomique_ia(
            parcelle=parcelle,
            type_alerte=type_alerte,
            contexte=prediction_ia["contexte"],
            action_fao_defaut=action_fao_defaut,
            confiance_ia=prediction_ia["confiance"],
        )
        db.add(Alerte(
            type_alerte=type_alerte,
            message=msg_alerte,
            statut="Non lue",
            id_parcelle=parcelle.id_parcelle,
        ))
        db.add(Recommandation(
            message=msg_reco,
            action_conseillee=action_reco,
            statut="Émise",
            id_parcelle=parcelle.id_parcelle,
        ))


@router.post("/mesures", response_model=MesureOut, status_code=status.HTTP_201_CREATED)
def enregistrer_mesure(
    mesure_in: MesureCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verifier_cle_api_iot),
):
    capteur = db.query(Capteur).filter(Capteur.id_capteur == mesure_in.id_capteur).first()
    if not capteur:
        raise HTTPException(status_code=404, detail="Capteur introuvable.")

    nouvelle_mesure = Mesure(id_capteur=mesure_in.id_capteur, valeur=mesure_in.valeur)
    db.add(nouvelle_mesure)
    db.flush()

    parcelle = db.query(Parcelle).filter(Parcelle.id_parcelle == capteur.id_parcelle).first()
    seuil = db.query(SeuilCulture).filter(SeuilCulture.id_seuil == parcelle.id_seuil).first()

    prediction_ia = evaluer_risque_ia(db, parcelle)
    alerte_deja_traitee = False

    if seuil:
        # Cas A : Déficit hydrique critique (Règle FAO-56 + IA)
        if capteur.type_capteur in ["Sol Surface", "Sol Racine"] and mesure_in.valeur < seuil.seuil_humidite_min:
            deficit_pct = round(seuil.seuil_humidite_min - mesure_in.valeur, 1)
            duree_minutes = max(10, min(60, round(deficit_pct * 15)))

            ajouter_alerte_sans_doublon(
                db=db,
                parcelle=parcelle,
                type_alerte="Sol Trop Sec",
                msg_alerte=(
                    f"[{capteur.type_capteur}] Humidité critique ({mesure_in.valeur}%) sur {parcelle.nom} "
                    f"(seuil min : {seuil.seuil_humidite_min}%, déficit : -{deficit_pct}%)."
                ),
                action_fao_defaut=f"Déclencher l'irrigation goutte-à-goutte pendant {duree_minutes} minutes.",
                prediction_ia=prediction_ia,
            )
            alerte_deja_traitee = True

        # Cas B : Stress thermique (Règle FAO-56 + IA)
        elif capteur.type_capteur == "Temp Air" and mesure_in.valeur > seuil.seuil_temp_max:
            ajouter_alerte_sans_doublon(
                db=db,
                parcelle=parcelle,
                type_alerte="Forte Chaleur",
                msg_alerte=f"Température élevée ({mesure_in.valeur}°C) sur {parcelle.nom} (seuil max : {seuil.seuil_temp_max}°C).",
                action_fao_defaut="Programmer un arrosage léger en fin de journée pour limiter l'évapotranspiration.",
                prediction_ia=prediction_ia,
            )
            alerte_deja_traitee = True

    # Cas C : Anticipation IA (aucun seuil dépassé, mais l'IA détecte un risque imminent)
    if not alerte_deja_traitee and prediction_ia["classe"] in [1, 2] and capteur.type_capteur in ["Sol Surface", "Sol Racine", "Temp Air"]:
        ctx = prediction_ia["contexte"]
        ajouter_alerte_sans_doublon(
            db=db,
            parcelle=parcelle,
            type_alerte="Pré-alerte IA",
            msg_alerte=(
                f"[IA Prédictive - {prediction_ia['confiance']}%] Risque de stress hydrique sur {parcelle.nom} "
                f"(Sol : {ctx['humidite']}%, Air : {ctx['temp_air']}°C, Pluie : {ctx['pluie']} mm)."
            ),
            action_fao_defaut="Prévoir un arrosage préventif léger de 15 minutes avant baisse critique.",
            prediction_ia=prediction_ia,
        )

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