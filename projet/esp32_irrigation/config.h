// config.h - Reglages a modifier. Le reste du programme ne change pas.
#pragma once

// 1 = simulation Wokwi (DHT22 a la place du SHT31)
// 0 = materiel reel (SHT31 en I2C)
#define MODE_SIMULATION 1

#if MODE_SIMULATION
  #define WIFI_SSID      "Wokwi-GUEST"
  #define WIFI_PASSWORD  ""
  #define WIFI_CHANNEL   6        // evite le balayage dans Wokwi
#else
  #define WIFI_SSID      "NOM_DU_WIFI"
  #define WIFI_PASSWORD  "MOT_DE_PASSE"   // ne pas publier ce fichier rempli
  #define WIFI_CHANNEL   0        // 0 = automatique
#endif

// Adresse de l'API, SANS "/" final et SANS la route.
//   ""                                  -> aucun envoi, affichage serie seul
//   "https://xxxx.trycloudflare.com"    -> Wokwi gratuit, via un tunnel
//   "http://192.168.1.20:8000"          -> materiel reel, API sur le meme reseau
#define API_BASE_URL   ""
#define API_ROUTE      "/iot/mesures"

// Duree entre deux cycles de mesure (ms)
const unsigned long INTERVALLE_MS = 10000;

// Calibration des sondes (valeurs brutes ADC, 0 a 4095).
// EXEMPLES a remplacer par les mesures reelles de chaque sonde.
const int SOL1_BRUT_SEC    = 3200;
const int SOL1_BRUT_HUMIDE = 1300;
const int SOL2_BRUT_SEC    = 3200;
const int SOL2_BRUT_HUMIDE = 1300;

// Debitmetre YF-S201 : f (Hz) = 7,5 x Q (L/min). A ajuster apres calibration.
const float DEBIT_HZ_PAR_L_MIN = 7.5f;

// Pluviometre a augets (contact reed, ID 5). Chaque bascule = MM_PAR_BASCULE mm.
// 0,2794 mm = valeur courante des pluviometres a augets du commerce : a verifier
// sur la fiche technique ou a calibrer avec un volume d'eau connu.
const float PLUIE_MM_PAR_BASCULE = 0.2794f;
// Delai anti-rebond du contact reed (ms) : une bascule ne compte qu'une fois.
const unsigned long PLUIE_ANTIREBOND_MS = 150;
