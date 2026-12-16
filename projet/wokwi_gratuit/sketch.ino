// Systeme d'irrigation

#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>

// ===== REGLAGES =====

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

// ===== CALCULS ET VALIDATIONS =====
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

// ===== PROGRAMME =====

#if MODE_SIMULATION
  #include <DHT.h>
  const int PIN_DHT = 4;
  DHT capteurAir(PIN_DHT, DHT22);
#else
  #include <Wire.h>
  #include <Adafruit_SHT31.h>
  const int PIN_SDA = 21;
  const int PIN_SCL = 22;
  Adafruit_SHT31 capteurAir = Adafruit_SHT31();
  bool airPret = false;
#endif

const int PIN_SOL_10CM = 34;   // ADC1
const int PIN_SOL_30CM = 35;   // ADC1
const int PIN_DEBIT    = 27;   // impulsions (via pont diviseur en reel)
const int PIN_PLUIE    = 26;   // pluviometre : contact reed vers GND (INPUT_PULLUP)

const int ESSAIS_MAX = 3;

volatile unsigned long impulsions = 0;
portMUX_TYPE verrou = portMUX_INITIALIZER_UNLOCKED;
unsigned long debutComptageUs = 0;
unsigned long dernierCycleMs = 0;

volatile unsigned long basculesPluie = 0;
volatile unsigned long derniereBasculeMs = 0;

void IRAM_ATTR compterImpulsion() {
  portENTER_CRITICAL_ISR(&verrou);
  impulsions = impulsions + 1;
  portEXIT_CRITICAL_ISR(&verrou);
}

void IRAM_ATTR compterBasculePluie() {
  unsigned long maintenant = millis();
  portENTER_CRITICAL_ISR(&verrou);
  if (maintenant - derniereBasculeMs >= PLUIE_ANTIREBOND_MS) {   // anti-rebond
    basculesPluie = basculesPluie + 1;
    derniereBasculeMs = maintenant;
  }
  portEXIT_CRITICAL_ISR(&verrou);
}

// ---------- Wi-Fi ----------
bool connecterWifi(unsigned long delaiMaxMs = 15000) {
  if (WiFi.status() == WL_CONNECTED) return true;
  Serial.printf("[WiFi] Connexion a %s", WIFI_SSID);
  WiFi.disconnect();
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD, WIFI_CHANNEL);
  unsigned long debut = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - debut < delaiMaxMs) {
    delay(250);
    Serial.print(".");
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf(" OK, IP %s\n", WiFi.localIP().toString().c_str());
    return true;
  }
  Serial.println(" ECHEC (nouvel essai au prochain cycle)");
  return false;
}

// ---------- Lecture des capteurs ----------
// Mediane de 15 lectures : elimine les pics de bruit.
int lireBrut(int broche) {
  const int N = 15;
  int v[N];
  for (int i = 0; i < N; i++) {
    int x = analogRead(broche);
    int j = i;
    while (j > 0 && v[j - 1] > x) { v[j] = v[j - 1]; j--; }
    v[j] = x;
    delay(5);
  }
  return v[N / 2];
}

float lireTemperature() {
#if MODE_SIMULATION
  return capteurAir.readTemperature();           // NAN en cas d'echec
#else
  if (!airPret) airPret = capteurAir.begin(0x44);
  if (!airPret) return NAN;
  float t = capteurAir.readTemperature();
  if (isnan(t)) airPret = false;                 // reinitialiser au prochain cycle
  return t;
#endif
}

float lireDebit() {
  portENTER_CRITICAL(&verrou);
  unsigned long n = impulsions;
  impulsions = 0;
  unsigned long maintenant = micros();
  portEXIT_CRITICAL(&verrou);
  unsigned long duree = maintenant - debutComptageUs;
  debutComptageUs = maintenant;
  return debitLMin(n, duree, DEBIT_HZ_PAR_L_MIN);
}

// Pluie (mm) tombee depuis la lecture precedente ; remet le compteur a zero.
float lirePluie() {
  portENTER_CRITICAL(&verrou);
  unsigned long n = basculesPluie;
  basculesPluie = 0;
  portEXIT_CRITICAL(&verrou);
  return pluieMm(n, PLUIE_MM_PAR_BASCULE);
}

// ---------- Envoi HTTP ----------
bool envoyerMesure(int idCapteur, float valeur) {
  char json[64];
  construireJson(json, sizeof(json), idCapteur, valeur);

  if (strlen(API_BASE_URL) == 0) {
    Serial.printf("[SANS ENVOI] %s\n", json);
    return true;
  }

  String url = String(API_BASE_URL) + API_ROUTE;

  for (int essai = 1; essai <= ESSAIS_MAX; essai++) {
    if (!connecterWifi()) return false;

    WiFiClient clientSimple;
    WiFiClientSecure clientTls;
    clientTls.setInsecure();   // TEST SEULEMENT : certificat HTTPS non verifie
    HTTPClient http;
    bool pret = url.startsWith("https://") ? http.begin(clientTls, url)
                                           : http.begin(clientSimple, url);
    if (!pret) {
      Serial.println("[HTTP] URL invalide : verifier API_BASE_URL");
      return false;
    }
    http.setConnectTimeout(8000);
    http.setTimeout(8000);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("X-API-Key", "3ph-pacte-iot-secret-2026");
    
    int code = http.POST(String(json));

    if (code >= 200 && code < 300) {
      Serial.printf("[HTTP %d] envoye %s\n", code, json);
      http.end();
      return true;
    }
    if (code > 0) {
      Serial.printf("[HTTP %d] refuse %s -> %s\n", code, json, http.getString().c_str());
    } else {
      Serial.printf("[HTTP] erreur reseau %d (%s)\n", code,
                    HTTPClient::errorToString(code).c_str());
    }
    http.end();

    if (!doitReessayer(code) || essai == ESSAIS_MAX) break;
    delay(1000UL * essai);     // attente croissante : 1 s puis 2 s
  }
  Serial.printf("[ABANDON] mesure du capteur %d non confirmee\n", idCapteur);
  return false;
}

void traiterSol(int idCapteur, int broche, int brutSec, int brutHumide) {
  int brut = lireBrut(broche);
  Serial.printf("Capteur %d : brut = %d\n", idCapteur, brut);
  if (!brutSolValide(brut)) {
    Serial.printf("[INVALIDE] capteur %d : verifier le cablage\n", idCapteur);
    return;
  }
  envoyerMesure(idCapteur, humiditeSol(brut, brutSec, brutHumide));
}

void cycleMesures() {
  Serial.println("---- nouveau cycle ----");
  // Le debit est lu en premier : la fenetre de comptage reste reguliere.
  float debit = lireDebit();
  float pluie = lirePluie();
  float temperature = lireTemperature();

  traiterSol(1, PIN_SOL_10CM, SOL1_BRUT_SEC, SOL1_BRUT_HUMIDE);
  traiterSol(2, PIN_SOL_30CM, SOL2_BRUT_SEC, SOL2_BRUT_HUMIDE);

  if (temperatureValide(temperature)) envoyerMesure(3, temperature);
  else Serial.println("[INVALIDE] capteur 3 : temperature illisible");

  if (debitValide(debit)) {
    if (debit > 0.0f && debit < 1.0f)
      Serial.println("[ATTENTION] debit sous la plage du YF-S201 (1 L/min)");
    envoyerMesure(4, debit);
  } else {
    Serial.println("[INVALIDE] capteur 4 : debit aberrant");
  }

  // Capteur 5 : pluie (mm tombes pendant ce cycle, 0.00 s'il n'a pas plu)
  if (pluieValide(pluie)) envoyerMesure(5, pluie);
  else Serial.println("[INVALIDE] capteur 5 : pluie aberrante");
}

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println(MODE_SIMULATION ? "Mode SIMULATION" : "Mode MATERIEL REEL");

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_SOL_10CM, ADC_11db);
  analogSetPinAttenuation(PIN_SOL_30CM, ADC_11db);

#if MODE_SIMULATION
  capteurAir.begin();
#else
  Wire.begin(PIN_SDA, PIN_SCL);
  airPret = capteurAir.begin(0x44);
  if (!airPret) Serial.println("[ERREUR] SHT31 introuvable a l'adresse 0x44");
#endif

  WiFi.mode(WIFI_STA);
  connecterWifi();

  pinMode(PIN_DEBIT, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_DEBIT), compterImpulsion, RISING);
  debutComptageUs = micros();

  pinMode(PIN_PLUIE, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_PLUIE), compterBasculePluie, FALLING);

  dernierCycleMs = millis();
}

void loop() {
  if (millis() - dernierCycleMs >= INTERVALLE_MS) {
    dernierCycleMs = millis();
    cycleMesures();
  }
  delay(10);
}
