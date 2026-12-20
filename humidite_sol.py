from cultures import obtenir_parametres

# Échelle relative d'humidité : 0 à 100 %
HUMIDITE_MIN = 0.0
HUMIDITE_MAX = 100.0

# Paramètres simplifiés de simulation
PROFONDEUR_SURFACE = 100
PART_EAU_SURFACE = 0.70
PART_EAU_RACINES = 0.30
RENDEMENT_EAU = 0.80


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

    # Quantité d'eau efficace
    eau_efficace = (pluie + irrigation) * RENDEMENT_EAU

    eau_surface = eau_efficace * PART_EAU_SURFACE
    eau_racines = eau_efficace * PART_EAU_RACINES

    # Apports d'eau
    apport_surface = (eau_surface / PROFONDEUR_SURFACE) * 100
    apport_racines = (eau_racines / profondeur_racines) * 100

    # Pertes d'eau liées à l'évapotranspiration
    perte_surface = et0 * 0.30
    perte_racines = ((et0 * 0.12) / profondeur_racines) * 100

    # Mise à jour des humidités
    humidite_surface += apport_surface - perte_surface
    humidite_racines += apport_racines - perte_racines

    # Respect des limites de l'échelle
    humidite_surface = limiter_humidite(humidite_surface)
    humidite_racines = limiter_humidite(humidite_racines)

    return humidite_surface, humidite_racines
