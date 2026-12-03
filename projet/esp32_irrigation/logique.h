// logique.h - Calculs et validations, sans dependance au materiel (testables sur PC).
#pragma once
#include <math.h>
#include <stdio.h>

// En dehors de cette plage : fil coupe, court-circuit ou saturation.
const int BRUT_MIN_VALIDE = 100;
const int BRUT_MAX_VALIDE = 4000;

inline bool brutSolValide(int brut) {
  return brut >= BRUT_MIN_VALIDE && brut <= BRUT_MAX_VALIDE;
}

// Tension elevee = sol sec. Resultat borne entre 0 et 100 %.
inline float humiditeSol(int brut, int brutSec, int brutHumide) {
  if (brutSec == brutHumide) return NAN;
  float pct = 100.0f * (float)(brutSec - brut) / (float)(brutSec - brutHumide);
  if (pct < 0.0f) pct = 0.0f;
  if (pct > 100.0f) pct = 100.0f;
  return pct;
}

inline bool temperatureValide(float t) {
  return !isnan(t) && t >= -40.0f && t <= 80.0f;
}

inline float debitLMin(unsigned long impulsions, unsigned long dureeUs, float hzParLMin) {
  if (dureeUs == 0 || hzParLMin <= 0.0f) return NAN;
  float frequence = (float)impulsions * 1000000.0f / (float)dureeUs;
  return frequence / hzParLMin;
}

// Marge au-dessus des 30 L/min du capteur ; au-dela, on suppose des parasites.
inline bool debitValide(float q) {
  return !isnan(q) && q >= 0.0f && q <= 35.0f;
}

// Pluie tombee pendant la fenetre de mesure = nombre de bascules x mm par bascule.
inline float pluieMm(unsigned long bascules, float mmParBascule) {
  if (mmParBascule <= 0.0f) return NAN;
  return (float)bascules * mmParBascule;
}

// Au-dela de 20 mm en un cycle de 10 s (>100 000 mm/h), on suppose des parasites.
inline bool pluieValide(float mm) {
  return !isnan(mm) && mm >= 0.0f && mm <= 20.0f;
}

// Format attendu par l'API : {"id_capteur": 1, "valeur": 18.5}
inline int construireJson(char* tampon, size_t taille, int idCapteur, float valeur) {
  return snprintf(tampon, taille, "{\"id_capteur\": %d, \"valeur\": %.2f}", idCapteur, valeur);
}

// Nouvel essai seulement si la mesure n'a probablement pas ete enregistree :
// -1 = connexion impossible, 408/429 = serveur occupe, 502/503/504 = passerelle.
// Un delai de reponse depasse n'est pas rejoue (risque de doublon).
inline bool doitReessayer(int code) {
  return code == -1 || code == 408 || code == 429 ||
         code == 502 || code == 503 || code == 504;
}
