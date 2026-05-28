# ⚽ Football Scouting — Projet Final Algo & BDD

**INSEEC MSc2 — Manager Data Marketing — Promo 2026**

Projet de scouting et de valorisation des joueurs de football : un pipeline complet (base SQL → Python → API → algorithme → dashboard) qui identifie les joueurs sous-évalués sur le marché des transferts.

---

## 🎯 Problématique métier

Sur le marché des transferts, les clubs disposent de budgets très inégaux. Identifier les joueurs **sous-évalués** — ceux dont les performances dépassent largement leur valeur marchande — est devenu un enjeu data marketing majeur (cf. les modèles de Brentford ou Brighton en Premier League).

> **Comment, à partir de données de performance, démographiques et de marché, peut-on construire un score de scouting permettant de détecter les pépites et les bonnes affaires ?**

Ce projet répond à la question en :
1. Modélisant une base SQL réaliste (clubs, joueurs, championnats, performances, compétitions)
2. Enrichissant les données joueur via une API externe (REST Countries)
3. Appliquant un algorithme de scoring multi-critères inspiré de la logique RFM
4. Restituant le tout dans un dashboard interactif Plotly

---

## 🏗️ Schéma de la base

7 tables, dont une **table de liaison many-to-many** (`player_competitions`) et une **table générée par le pipeline Python** (`scouting_results`).

![Schéma de la base](docs/schema_capture.png)

> Le fichier source au format DBML pour dbdiagram.io est dans `docs/schema.dbml`.

**Relations :**
- `leagues` 1 → N `clubs` 1 → N `players` 1 → 1 `performances`
- `players` N ↔ N `competitions` (via `player_competitions`)
- `players` 1 → 1 `scouting_results` (résultat du pipeline)

**Contraintes implémentées :**
- ✅ Plusieurs `FOREIGN KEY` (clubs.league_id, players.club_id, performances.player_id…)
- ✅ Plusieurs `NOT NULL` (full_name, nationality, age, market_value…)
- ✅ `UNIQUE` sur `leagues.name` et `competitions.name`
- ✅ Clés composites sur la table de liaison

---

## 📁 Structure du repo

```
.
├── README.md
├── .env.example                 # template du fichier .env
├── .gitignore
├── requirements.txt
├── sql/
│   └── schema.sql               # création BDD + tables + vue + fonction + 7 requêtes
├── python/
│   ├── 01_generate_dataset.py   # génération du dataset football
│   ├── 02_load_to_mysql.py      # chargement des CSV dans MySQL
│   └── 03_scouting_pipeline.py  # pipeline principal (API + algo + écriture)
├── dashboard/
│   └── app.py                   # dashboard Plotly Dash
├── data/                        # CSV générés
│   ├── leagues.csv
│   ├── clubs.csv
│   ├── players.csv
│   ├── performances.csv
│   ├── competitions.csv
│   └── player_competitions.csv
└── docs/
    ├── schema.dbml              # source dbdiagram.io
    └── schema_capture.png       # capture du schéma
```

---

## 🚀 Installation et exécution

### 1. Prérequis

- Python 3.10+
- MySQL 8+ (local ou distant)
- Un fichier `.env` à la racine (cf. `.env.example`)

### 2. Cloner et installer

```bash
git clone https://github.com/<votre-pseudo>/football-scouting.git
cd football-scouting

# Environnement virtuel
python -m venv venv
source venv/bin/activate   # sur Windows : venv\Scripts\activate

# Dépendances
pip install -r requirements.txt
```

### 3. Configurer le `.env`

Copier `.env.example` en `.env` et renseigner ses identifiants MySQL :

```dotenv
MYSQL_USER=root
MYSQL_PASSWORD=monMotDePasseSecret
MYSQL_HOST=localhost
MYSQL_PORT=3306
```

> ⚠️ **Le fichier `.env` est dans `.gitignore`** — il ne sera jamais commité.

### 4. Lancer la pipeline complète

```bash
# Étape 1 — Générer le dataset (CSV dans /data)
python python/01_generate_dataset.py

# Étape 2 — Créer la base MySQL et charger les CSV
python python/02_load_to_mysql.py

# Étape 3 — Pipeline de scouting (API + algo + table scouting_results)
python python/03_scouting_pipeline.py

# Étape 4 — Lancer le dashboard
python dashboard/app.py
# Puis ouvrir http://127.0.0.1:8050
```

---

## 🧠 L'algorithme de scouting

Le **Scouting Index** est un score sur 15 (3 dimensions × 5 points) calculé pour chaque joueur :

| Dimension | Calcul | Logique métier |
|---|---|---|
| **Performance** | Buts + passes décisives + précision passes | Récompense le rendement offensif et la fiabilité |
| **Potential** | Inverse de l'âge | Récompense la jeunesse (= revente future) |
| **Value** | (Buts + passes) / valeur marchande | Récompense les joueurs sous-évalués |

Chaque dimension est convertie en **quintile** (1 à 5) via `pd.qcut`, puis sommée. Les joueurs sont ensuite segmentés :

- 🌟 **Pépite à signer** : jeune + très performant
- 💰 **Bonne affaire** : très performant + sous-évalué
- 🏆 **Star confirmée** : très performant (tous âges, prix élevé)
- 🌱 **Jeune prometteur** : jeune + sous-évalué + perf moyenne
- 👴 **Joueur expérimenté** : vieux mais encore performant
- 👁️ **À surveiller** : profil moins prioritaire

---

## 🔌 Enrichissement API

Le pipeline appelle **[REST Countries API](https://restcountries.com)** pour enrichir chaque joueur avec le continent, la sous-région et la population de son pays.
👉 Cela permet d'analyser le marché par zone géographique (ex. quel continent a la meilleure valeur moyenne ?).

---

## 📊 Dashboard

Le dashboard Plotly Dash affiche :

- **4 KPIs** : nombre de joueurs, valeur cumulée, score moyen, buts cumulés
- **3 graphiques** : scatter perf/prix, bar segments, bar continents
- **3 filtres interactifs** : championnat, poste, tranche d'âge
- **1 callback** central qui met tout à jour en temps réel
- Une **table top 10** des meilleurs joueurs à scouter selon les filtres appliqués

---

## ✅ Conformité au cahier des charges

| Exigence | Statut | Localisation |
|---|---|---|
| Schéma dbdiagram.io | ✅ | `docs/schema.dbml` |
| 3+ tables avec relations | ✅ (7 tables) | `sql/schema.sql` |
| Relation many-to-many | ✅ | `player_competitions` |
| Fichier SQL création + données | ✅ | `sql/schema.sql` + `02_load_to_mysql.py` |
| FOREIGN KEY | ✅ (5 occurrences) | `sql/schema.sql` |
| NOT NULL / UNIQUE | ✅ (multiples) | `sql/schema.sql` |
| 5+ requêtes SELECT diverses | ✅ (7 requêtes : WHERE, GROUP BY, HAVING, ORDER BY, LIMIT) | bas de `sql/schema.sql` |
| Jointure 3+ tables | ✅ (jusqu'à 4 tables) | requêtes 3, 5, 7 |
| Sous-requête OU CTE | ✅ (les deux) | requêtes 4 et 5 |
| Vue (CREATE VIEW) | ✅ | `v_player_full` dans `sql/schema.sql` |
| Fonction OU procédure stockée | ✅ | fonction `value_index()` |
| Script Python connecté à la base | ✅ | `02_load_to_mysql.py`, `03_scouting_pipeline.py` |
| Manipulation pandas | ✅ | tous les scripts Python |
| Appel API externe | ✅ | REST Countries dans `03_scouting_pipeline.py` |
| Algorithme marketing | ✅ | Scouting Index (scoring multi-critères) |
| Écriture nouvelle table MySQL | ✅ | `scouting_results` |
| Code commenté + fonctions paramétrées | ✅ | toutes les fonctions ont docstring + params |
| Dashboard Plotly fonctionnel | ✅ | `dashboard/app.py` |
| 3+ KPIs | ✅ (4 KPIs) | dashboard |
| 2+ graphiques | ✅ (3 graphes) | dashboard |
| Filtre interactif | ✅ (3 filtres) | dashboard |
| Callback | ✅ | `update_dashboard()` |
| README complet | ✅ | ce fichier |
| Capture du schéma | ✅ | `docs/schema_capture.png` |

---

## 👤 Auteur

**Enzo** — INSEEC MSc2 Manager Data Marketing — Lyon — 2026

> Projet final du module *Algo & BDD* encadré par Nejma HAMMOUTOU.
