import re
from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..ai_service import evaluer_risque_ia, generer_conseil_agronomique_ia
from ..database import get_db
from ..models import Capteur, Mesure, Parcelle, SeuilCulture, Alerte, Recommandation, Utilisateur
from ..schemas import (
    MesureCreate,
    MesureOut,
    IrrigationCreate,
    AlerteOut,
    AlerteUpdate,
    RecommandationOut,
    RecommandationUpdate,
)
from ..security import get_current_user, verifier_cle_api_iot

router = APIRouter(prefix="/iot", tags=["Mesures IoT, Alertes & Recommandations"])


def ajouter_alerte_sans_doublon(
    db: Session,
    parcelle: Parcelle,
    type_alerte: str,
    msg_alerte: str,
    action_fao_defaut: str,
    prediction_ia: dict,
    forcer_hors_ligne: bool = False,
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
            forcer_hors_ligne=forcer_hors_ligne,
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
    seuil = (
        db.query(SeuilCulture).filter(SeuilCulture.id_seuil == parcelle.id_seuil).first()
        if parcelle
        else None
    )

    if parcelle:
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
                    forcer_hors_ligne=mesure_in.forcer_hors_ligne,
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
                    forcer_hors_ligne=mesure_in.forcer_hors_ligne,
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
                forcer_hors_ligne=mesure_in.forcer_hors_ligne,
            )

    db.commit()
    db.refresh(nouvelle_mesure)
    return nouvelle_mesure


@router.get("/mesures/{id_capteur}", response_model=List[MesureOut])
def historique_mesures_capteur(
    id_capteur: int,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    return (
        db.query(Mesure)
        .filter(Mesure.id_capteur == id_capteur)
        .order_by(Mesure.date_heure.desc(), Mesure.id_mesure.desc())
        .limit(limit)
        .all()
    )


@router.get("/mesures-parcelle/{id_parcelle}")
def historique_mesures_parcelle(
    id_parcelle: int,
    jours: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    """Regroupe les séries temporelles des 5 capteurs d'une parcelle en un seul appel."""
    parcelle = db.query(Parcelle).filter(Parcelle.id_parcelle == id_parcelle).first()
    if not parcelle:
        raise HTTPException(status_code=404, detail="Parcelle introuvable.")

    debut = datetime.now() - timedelta(days=jours)
    lignes = (
        db.query(Mesure, Capteur.type_capteur, Capteur.unite_mesure)
        .join(Capteur, Mesure.id_capteur == Capteur.id_capteur)
        .filter(Capteur.id_parcelle == id_parcelle, Mesure.date_heure >= debut)
        .order_by(Mesure.date_heure.asc(), Mesure.id_mesure.asc())
        .all()
    )

    series: dict[str, list[dict]] = {}
    for mesure, type_capteur, unite in lignes:
        series.setdefault(type_capteur, []).append({
            "id_mesure": mesure.id_mesure,
            "id_capteur": mesure.id_capteur,
            "valeur": mesure.valeur,
            "unite": unite,
            "date_heure": mesure.date_heure.isoformat(),
        })

    return {
        "id_parcelle": parcelle.id_parcelle,
        "nom": parcelle.nom,
        "culture": parcelle.type_culture,
        "series": series,
    }


@router.post("/irrigations", status_code=status.HTTP_201_CREATED)
def enregistrer_irrigation(
    data: IrrigationCreate,
    tarif_m3_fcfa: float = Query(250.0, ge=0.0),
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    """Enregistre un volume irrigué (en L) sur le débitmètre de la parcelle (ex. clic sur 'Appliquée')."""
    if data.duree_minutes <= 0 or data.duree_minutes > 240:
        raise HTTPException(status_code=400, detail="Durée d'irrigation invalide (entre 1 et 240 min).")
    if data.debit_litres_min <= 0:
        raise HTTPException(status_code=400, detail="Débit invalide (doit être strictement positif).")

    debitmetre = (
        db.query(Capteur)
        .filter(Capteur.id_parcelle == data.id_parcelle, Capteur.type_capteur == "Débitmètre")
        .first()
    )
    if not debitmetre:
        raise HTTPException(status_code=404, detail="Débitmètre introuvable pour cette parcelle.")

    reco_statut = None
    if data.id_recommandation is not None:
        reco = (
            db.query(Recommandation)
            .filter(Recommandation.id_recommandation == data.id_recommandation)
            .first()
        )
        if not reco:
            raise HTTPException(status_code=404, detail="Recommandation introuvable.")
        if reco.id_parcelle != data.id_parcelle:
            raise HTTPException(
                status_code=400,
                detail="La recommandation ne correspond pas à la parcelle sélectionnée.",
            )
        reco.statut = "Appliquée"
        reco_statut = reco.statut

    volume_litres = round(data.duree_minutes * data.debit_litres_min, 2)
    mesure = Mesure(id_capteur=debitmetre.id_capteur, valeur=volume_litres)
    db.add(mesure)

    db.commit()
    db.refresh(mesure)
    volume_m3 = round(volume_litres / 1000.0, 3)

    return {
        "id_mesure": mesure.id_mesure,
        "id_parcelle": data.id_parcelle,
        "volume_litres": volume_litres,
        "volume_m3": volume_m3,
        "cout_fcfa": round(volume_m3 * tarif_m3_fcfa, 2),
        "recommandation_statut": reco_statut,
    }


@router.get("/alertes", response_model=List[AlerteOut])
def lister_alertes(
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    return (
        db.query(Alerte)
        .order_by(Alerte.date_heure.desc(), Alerte.id_alerte.desc())
        .all()
    )


@router.patch("/alertes/{id_alerte}", response_model=AlerteOut)
def changer_statut_alerte(
    id_alerte: int,
    maj: AlerteUpdate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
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
    current_user: Utilisateur = Depends(get_current_user),
):
    return (
        db.query(Recommandation)
        .order_by(Recommandation.date_heure.desc(), Recommandation.id_recommandation.desc())
        .all()
    )


@router.patch("/recommandations/{id_recommandation}", response_model=RecommandationOut)
def changer_statut_recommandation(
    id_recommandation: int,
    maj: RecommandationUpdate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    if maj.statut not in ["Émise", "Appliquée", "Ignorée"]:
        raise HTTPException(status_code=400, detail="Statut de recommandation invalide.")

    recommandation = (
        db.query(Recommandation)
        .filter(Recommandation.id_recommandation == id_recommandation)
        .first()
    )
    if not recommandation:
        raise HTTPException(status_code=404, detail="Recommandation introuvable.")

    recommandation.statut = maj.statut
    db.commit()
    db.refresh(recommandation)
    return recommandation


@router.get("/synthese-hydrique")
def bilan_hydrique_global(
    tarif_m3_fcfa: float = Query(250.0, ge=0.0),
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    total_litres = float(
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
        "tarif_m3_fcfa": tarif_m3_fcfa,
        "alertes_non_lues": alertes_non_lues,
    }


@router.get("/consommation-eau")
def consommation_eau_journaliere(
    jours: int = Query(30, ge=1, le=90),
    tarif_m3_fcfa: float = Query(250.0, ge=0.0),
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    """Séries journalières par culture (m³ et FCFA) pour les graphiques Agriculteur et Admin."""
    aujourd_hui = datetime.now().date()
    date_debut = aujourd_hui - timedelta(days=jours - 1)

    lignes = (
        db.query(
            func.date(Mesure.date_heure).label("jour"),
            Parcelle.type_culture.label("culture"),
            func.coalesce(func.sum(Mesure.valeur), 0.0).label("total_litres"),
        )
        .join(Capteur, Mesure.id_capteur == Capteur.id_capteur)
        .join(Parcelle, Capteur.id_parcelle == Parcelle.id_parcelle)
        .filter(
            Capteur.type_capteur == "Débitmètre",
            func.date(Mesure.date_heure) >= date_debut,
        )
        .group_by(func.date(Mesure.date_heure), Parcelle.type_culture)
        .all()
    )

    par_jour = {
        (date_debut + timedelta(days=i)).isoformat(): {
            "date": (date_debut + timedelta(days=i)).isoformat(),
            "tomate_m3": 0.0,
            "oignon_m3": 0.0,
            "piment_m3": 0.0,
            "total_m3": 0.0,
            "cout_fcfa": 0.0,
        }
        for i in range(jours)
    }

    for jour, culture, total_litres in lignes:
        cle_jour = str(jour)[:10]
        if cle_jour not in par_jour:
            continue
        cle_culture = f"{culture.strip().lower()}_m3"
        m3 = round(float(total_litres) / 1000.0, 3)
        if cle_culture in par_jour[cle_jour]:
            par_jour[cle_jour][cle_culture] = round(par_jour[cle_jour][cle_culture] + m3, 3)

    resultat = []
    for entree in par_jour.values():
        total = round(entree["tomate_m3"] + entree["oignon_m3"] + entree["piment_m3"], 3)
        entree["total_m3"] = total
        entree["cout_fcfa"] = round(total * tarif_m3_fcfa, 2)
        resultat.append(entree)

    return {"jours": jours, "tarif_m3_fcfa": tarif_m3_fcfa, "points": resultat}


@router.get("/sante-ia")
def sante_ia_et_statuts(
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    """Statistiques [Gemini IA] / [Groq] / [FAO-56] et score moyen Random Forest."""
    recos = db.query(Recommandation).all()
    sources = {"gemini": 0, "groq": 0, "fao56": 0}
    statuts = {"Emise": 0, "Appliquee": 0, "Ignoree": 0}
    scores = []

    for r in recos:
        msg = r.message or ""
        if msg.startswith("[Gemini IA"):
            sources["gemini"] += 1
        elif msg.startswith("[Groq"):
            sources["groq"] += 1
        else:
            sources["fao56"] += 1

        m = re.search(r"Random Forest\s+(\d+(?:\.\d+)?)%", msg)
        if m:
            scores.append(float(m.group(1)))

        s = (r.statut or "").lower()
        if "appliqu" in s:
            statuts["Appliquee"] += 1
        elif "ignor" in s:
            statuts["Ignoree"] += 1
        else:
            statuts["Emise"] += 1

    return {
        "total_recommandations": len(recos),
        "sources": sources,
        "statuts": statuts,
        "confiance_moyenne_rf": round(sum(scores) / len(scores), 1) if scores else 0.0,
    }
