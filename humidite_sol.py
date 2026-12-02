
from cultures import obtenir_parametres

# Limites de l'humidité simulée (échelle ESP32 : 0 à 100 %)
HUMIDITE_MIN = 0.0
HUMIDITE_MAX = 100.0

PROFONDEUR_SURFACE = 100


def limiter_humidite(valeur):
    return max(HUMIDITE_MIN, min(HUMIDITE_MAX, valeur))


def simuler_humidite(
    culture,
    et0,
    pluie=0,
    irrigation=0,
    humidite_surface=60.0,
    humidite_racines=60.0
):
    parametres = obtenir_parametres(culture)
    profondeur_racines = parametres["profondeur_racines"]

    # Répartition simplifiée de l'eau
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
