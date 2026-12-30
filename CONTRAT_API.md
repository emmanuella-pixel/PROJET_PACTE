# Contrat d'API — Projet 3pH / PACTE (Backend FastAPI)

- **Base URL locale :** `http://127.0.0.1:8000`
- **Documentation interactive (Swagger) :** `http://127.0.0.1:8000/docs`
- **Test rapide serveur :** `GET /` → `{"status": "online", "projet": "3pH", "site": "Bobo-Dioulasso"}`

## 1. CORS & ouverture du frontend

Ne jamais ouvrir le frontend en double-clic (`file://`). Utiliser un serveur local sur une des origines autorisées dans `backend/app/main.py` :

- `http://localhost:5173` / `http://127.0.0.1:5173` (Vite / Bolt.new)
- `http://localhost:5500` / `http://127.0.0.1:5500` (VS Code Live Server)
- `http://localhost:3000` / `http://127.0.0.1:3000` (port dev alternatif)

## 2. Authentification & Sécurité

- **Routes utilisateur (JWT Bearer) :** envoyer l'en-tête `Authorization: Bearer <access_token>` retourné par `POST /auth/login`.
- **Route IoT (`POST /iot/mesures`) :** protégée par `X-API-Key: <IOT_API_KEY>`. **Ne jamais exposer `IOT_API_KEY` dans le JavaScript du frontend** ; l'ingestion passe par l'ESP32, `simulation/envoie_api.py`, `backend/meteo_reelle_bobo.py` ou Swagger/PowerShell.
- **Compte administrateur à l'inscription :** `POST /auth/register` exige `code_admin` (variable `ADMIN_INVITE_CODE` de `backend/.env`, valeur par défaut `PACTE-2026`) uniquement si `role == "administrateur"`.

## 3. Endpoints `/auth`

| Méthode | Route | Accès | Corps JSON | Réponse |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Public | `{ nom, email, mot_de_passe, role="agriculteur", code_admin? }` | `201` `{ id_user, nom, email, role }` |
| `POST` | `/auth/login` | Public | `{ email, mot_de_passe }` | `200` `{ access_token, token_type, id_user, email, role, nom }` |
| `GET` | `/auth/me` | JWT | — | `200` `{ id_user, nom, email, role }` |
| `GET` | `/auth/users` | Admin | — | `200` `[{ id_user, nom, email, role }]` |
| `PATCH` | `/auth/users/{id_user}/role` | Admin | `{ role: "agriculteur" \| "administrateur" }` | `200` `{ id_user, nom, email, role }` |

## 4. Endpoints `/exploitation`

| Méthode | Route | Accès | Corps JSON | Réponse |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/exploitation/fermes` | JWT | — | `[{ id_ferme, nom, localisation, superficie_totale }]` |
| `GET` | `/exploitation/parcelles` | JWT | — | Admin : toutes ; Agriculteur : celles liées à son `id_user` |
| `POST` | `/exploitation/parcelles` | Admin | `{ nom, superficie, type_culture, id_user?, id_ferme, id_seuil }` | `201` `ParcelleOut` |
| `PATCH` | `/exploitation/parcelles/{id_parcelle}` | Admin | `{ nom?, id_user?, id_seuil? }` (`id_user: null` pour désassigner) | `200` `ParcelleOut` |
| `GET` | `/exploitation/seuils` | JWT | — | `[{ id_seuil, type_culture, seuil_humidite_min, seuil_temp_max }]` |
| `POST` | `/exploitation/seuils` | Admin | `{ type_culture, seuil_humidite_min, seuil_temp_max }` | `201` `SeuilCultureOut` |
| `PATCH` | `/exploitation/seuils/{id_seuil}` | Admin | `{ seuil_humidite_min?, seuil_temp_max? }` | `200` `SeuilCultureOut` |
| `GET` | `/exploitation/capteurs` | JWT | — | `[{ id_capteur, reference, type_capteur, unite_mesure, statut, id_parcelle }]` |
| `POST` | `/exploitation/capteurs` | Admin | `{ reference, type_capteur, unite_mesure, statut="Actif", id_parcelle }` | `201` `CapteurOut` |
| `PATCH` | `/exploitation/capteurs/{id_capteur}` | Admin | `{ statut }` | `200` `CapteurOut` |

- **Statuts capteur autorisés :** `"Actif"`, `"Attention"`, `"Maintenance"`, `"Hors-ligne"`.
- **Seuils Farako-Bâ actuels :** Tomate `60 % / 36 °C` (`id_seuil: 1`), Oignon `70 % / 35 °C` (`id_seuil: 2`), Piment `70 % / 35 °C` (`id_seuil: 3`).
- **Parcelles actuelles :** Parcelle 1 Tomates (`1500 m²`), Parcelle 2 Oignons (`1200 m²`), Parcelle 3 Piments (`1000 m²`).

## 5. Endpoints `/iot`

| Méthode | Route | Accès | Paramètres / Corps | Réponse |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/iot/mesures` | `X-API-Key` | `{ id_capteur, valeur, forcer_hors_ligne=false }` | `201` `{ id_mesure, id_capteur, valeur, date_heure }` |
| `GET` | `/iot/mesures/{id_capteur}` | JWT | `?limit=50` (`1..500`) | `[{ id_mesure, id_capteur, valeur, date_heure }]` |
| `GET` | `/iot/mesures-parcelle/{id_parcelle}` | JWT | `?jours=7` (`1..90`) | `{ id_parcelle, nom, culture, series: { [type_capteur]: [{ id_mesure, id_capteur, valeur, unite, date_heure }] } }` |
| `POST` | `/iot/irrigations` | JWT | `?tarif_m3_fcfa=250` + `{ id_parcelle, duree_minutes, debit_litres_min=10.0, id_recommandation? }` | `201` `{ id_mesure, id_parcelle, volume_litres, volume_m3, cout_fcfa, recommandation_statut }` |
| `GET` | `/iot/alertes` | JWT | — | `[{ id_alerte, type_alerte, message, date_heure, statut, id_parcelle }]` |
| `PATCH` | `/iot/alertes/{id_alerte}` | JWT | `{ statut: "Non lue" \| "Lue" \| "Traitée" }` | `200` `AlerteOut` |
| `GET` | `/iot/recommandations` | JWT | — | `[{ id_recommandation, message, date_heure, statut, action_conseillee, id_parcelle }]` |
| `PATCH` | `/iot/recommandations/{id_recommandation}` | JWT | `{ statut: "Émise" \| "Appliquée" \| "Ignorée" }` | `200` `RecommandationOut` |
| `GET` | `/iot/synthese-hydrique` | JWT | `?tarif_m3_fcfa=250` | `{ volume_eau_litres, volume_eau_m3, cout_estime_fcfa, tarif_m3_fcfa, alertes_non_lues }` |
| `GET` | `/iot/consommation-eau` | JWT | `?jours=30&tarif_m3_fcfa=250` (`jours: 1..90`) | `{ jours, tarif_m3_fcfa, points: [{ date, tomate_m3, oignon_m3, piment_m3, total_m3, cout_fcfa }] }` |
| `GET` | `/iot/sante-ia` | JWT | — | `{ total_recommandations, sources: { gemini, groq, fao56 }, statuts: { Emise, Appliquee, Ignoree }, confiance_moyenne_rf }` |

## 6. Points d'attention pour le frontend

1. **Accents sur les statuts de recommandation :** `PATCH /iot/recommandations/{id}` attend les chaînes accentuées (`"Émise"`, `"Appliquée"`, `"Ignorée"`), tandis que les clés retournées dans `GET /iot/sante-ia` (`statuts`) sont sans accent (`Emise`, `Appliquee`, `Ignoree`).
2. **Action « Appliquer » une recommandation :** préférer appeler `POST /iot/irrigations` avec `id_recommandation` pour enregistrer le volume irrigué sur le débitmètre **et** passer la recommandation à `"Appliquée"` en une seule requête.
3. **Filtrage des parcelles côté Agriculteur :** pour qu'un compte agriculteur voie les parcelles P1–P3 dans `/exploitation/parcelles`, il faut d'abord les lui assigner via `PATCH /exploitation/parcelles/{id_parcelle}` depuis un compte administrateur.
4. **Repli hors-ligne (démo jury) :** passer `"forcer_hors_ligne": true` sur `POST /iot/mesures` (via Swagger/PowerShell) force la recommandation `[FAO-56 / Random Forest ...]` sans couper le Wi-Fi.
5. **Anti-doublon alertes :** pas de nouvelle alerte du même `type_alerte` sur une même parcelle pendant 10 minutes tant qu'une alerte `"Non lue"` existe.