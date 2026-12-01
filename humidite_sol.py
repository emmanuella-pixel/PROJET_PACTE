
from cultures import obtenir_parametres

# Paramètres généraux du sol (hypothèses provisoires)
CAPACITE_CHAMP = 15.0
POINT_FLETRISSEMENT = 6.0

PROFONDEUR_SURFACE = 100


def limiter_humidite(valeur):
    return max(
        POINT_FLETRISSEMENT,
        min(CAPACITE_CHAMP, valeur)
    )


def simuler_humidite(
    culture,
    et0,
    pluie=0,
    irrigation=0,
    humidite_surface=15.0,
    humidite_racines=15.0
):

    parametres = obtenir_parametres(culture)

    profondeur_racines = parametres["profondeur_racines"]

    # Répartition de l'eau entre surface et racines
    eau_efficace = (pluie + irrigation) * 0.80

    eau_surface = eau_efficace * 0.70
    eau_racines = eau_efficace * 0.30

    apport_surface = (eau_surface / PROFONDEUR_SURFACE) * 100
    apport_racines = (eau_racines / profondeur_racines) * 100

    # Pertes d'eau simplifiées
    perte_surface = et0 * 0.30
    perte_racines = ((et0 * 0.12) / profondeur_racines) * 100

    humidite_surface += apport_surface - perte_surface
    humidite_racines += apport_racines - perte_racines

    humidite_surface = limiter_humidite(humidite_surface)
    humidite_racines = limiter_humidite(humidite_racines)

    return humidite_surface, humidite_racines
