# Systeme d'irrigation IoT - Personne 2

Statut : programme compile pour ESP32 (core 3.3.13). Simulation Wokwi a executer.
Rien n'a ete teste sur du materiel physique.

## Etape 1 - Lancer la simulation avec Wokwi GRATUIT (sans API)
Importer des fichiers est payant : on ne fait que copier-coller.
1. Ouvrir https://wokwi.com/projects/new/esp32
2. Onglet sketch.ino : tout remplacer par le contenu de wokwi_gratuit/sketch.ino
   (programme complet en un seul fichier).
3. Onglet diagram.json : tout remplacer par le contenu de wokwi_gratuit/diagram.json.
4. Onglet "Library Manager", bouton bleu "+" : chercher puis cliquer sur
   "DHT sensor library", puis sur "Adafruit Unified Sensor".
   Ne pas choisir "Upload a Library" (payant).
5. Cliquer sur le bouton vert "Start".
6. Dans le moniteur serie, attendre au moins deux cycles (10 s chacun).

Resultat attendu (a partir du 2e cycle, environ) :
  Capteur 1 et 2 : humidite proche de 63 %
  Capteur 3      : {"id_capteur": 3, "valeur": 24.50}
  Capteur 4      : valeur proche de 10.00
  Capteur 5      : {"id_capteur": 5, "valeur": 0.00} (aucune pluie)

  Pluie (capteur 5) : dans Wokwi, chaque clic sur le bouton bleu = une bascule
  du pluviometre = 0.28 mm. Cliquer 3 fois pendant un cycle -> valeur 0.84.
  La valeur envoyee est la pluie tombee depuis l'envoi precedent (en mm).
## Etape 2 - Envoyer vers FastAPI
Le Wokwi gratuit ne peut pas joindre "localhost" : il faut une URL publique.
1. pip install fastapi uvicorn
2. Dans le dossier api_test : uvicorn api_test:app --port 8000
   (ou lancer l'API de la Personne 1)
3. Installer cloudflared (Cloudflare), puis dans un 2e terminal :
   cloudflared tunnel --url http://localhost:8000
4. Copier l'adresse https://....trycloudflare.com dans API_BASE_URL (en haut de
   sketch.ino dans Wokwi), sans "/" final.
5. Relancer la simulation : les lignes doivent afficher [HTTP 201] (ou 200)
   et l'API doit afficher "Recu : ...".
6. Verifier sur http://localhost:8000/iot/mesures (API de test).

ATTENTION : tant que le tunnel tourne, toute personne ayant l'adresse peut
acceder a l'API. N'envoyer que des donnees de test et arreter le tunnel
(Ctrl+C) apres le test. La passerelle publique de Wokwi est surveillee :
ne rien envoyer de confidentiel.

## Passage au materiel reel (semestre 2)
Utiliser le dossier esp32_irrigation (version en plusieurs fichiers).
- config.h : MODE_SIMULATION 0, Wi-Fi, API_BASE_URL (IP du PC),
  et lancer l'API avec --host 0.0.0.0
- Arduino IDE : mettre les fichiers dans un dossier "esp32_irrigation" et
  renommer sketch.ino en esp32_irrigation.ino ; carte "ESP32 Dev Module".
- Bibliotheques : DHT sensor library, Adafruit Unified Sensor,
  Adafruit SHT31 Library.
- Pluviometre a augets (capteur 5) : contact reed entre GPIO 26 et GND (pull-up
  interne, pas de resistance). Ajuster PLUIE_MM_PAR_BASCULE selon la fiche
  technique du pluviometre. L'API de la Personne 1 doit accepter id_capteur = 5.
