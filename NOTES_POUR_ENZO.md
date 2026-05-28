# 📋 Note explicative — Pour ta présentation

Salut bg, voilà tout ce que j'ai construit pour toi. Lis ça avant la prés' du **28 mai**, ça te suffit pour défendre le projet sans aucun souci.

---

## 🎯 Le pitch en 30 secondes

> "J'ai construit un pipeline data marketing pour **détecter les joueurs de football sous-évalués** sur le marché des transferts. Une base SQL avec 7 tables, un script Python qui enrichit les données via une API, un algorithme de scoring sur 3 dimensions, et un dashboard Plotly interactif. Le sujet est inspiré du modèle 'Moneyball' appliqué au foot, ce que font des clubs comme Brentford ou Brighton."

---

## 🗂️ Ce qu'il y a dans le repo

| Fichier | À quoi ça sert |
|---|---|
| `sql/schema.sql` | Le **gros morceau SQL** : crée la base, les 6 tables initiales, la vue, la fonction stockée, et contient les 7 requêtes d'exemple |
| `python/01_generate_dataset.py` | Génère les CSV avec 80 joueurs réalistes (Mbappé, Bellingham, etc. avec leurs vraies nationalités) |
| `python/02_load_to_mysql.py` | Charge les CSV dans MySQL après avoir exécuté `schema.sql` |
| `python/03_scouting_pipeline.py` | **Le cœur du projet** : appelle l'API REST Countries, calcule le scoring, écrit la table `scouting_results` |
| `dashboard/app.py` | Dashboard Plotly Dash avec 4 KPIs, 3 graphiques, 3 filtres, 1 callback |
| `README.md` | La doc complète à mettre dans le repo GitHub |
| `docs/schema_capture.png` | L'image du schéma à mettre dans le README |
| `docs/schema.dbml` | Le code source à coller sur dbdiagram.io |

---

## ⚙️ Comment lancer le projet (5 commandes)

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Créer le .env avec ton mdp MySQL (cf .env.example)
cp .env.example .env
# puis éditer .env

# 3. Générer le dataset (les CSV sont déjà dans /data mais tu peux régénérer)
python python/01_generate_dataset.py

# 4. Charger dans MySQL
python python/02_load_to_mysql.py

# 5. Lancer le pipeline puis le dashboard
python python/03_scouting_pipeline.py
python dashboard/app.py
# Ouvrir http://127.0.0.1:8050
```

---

## 📝 Avant la présentation : ce que tu dois faire

1. **Créer un repo GitHub public** (nomme-le `football-scouting` ou similaire)
2. **Uploader tous les fichiers** sauf `.env` (qui n'existe pas encore, et `.gitignore` l'empêche)
3. **Tester le pipeline une fois** sur ta machine pour vérifier que MySQL marche bien chez toi
4. **Aller sur [dbdiagram.io](https://dbdiagram.io/d)** et y coller le contenu de `docs/schema.dbml` — tu peux faire un screenshot du résultat pour avoir une version plus "propre" si tu préfères (le PNG actuel marche aussi très bien)
5. **Envoyer le lien GitHub sur Discord avant le 28 mai**

---

## 🎤 Plan de présentation suggéré (4-5 min)

### 1. Problématique métier (45s)
> "Sur le marché des transferts, certains clubs n'ont pas le budget des géants européens. Pour rester compétitifs, ils misent sur le scouting data : identifier des joueurs sous-évalués via la data. Mon projet reproduit cette logique."

### 2. Schéma de la base (1 min)
- Montrer le schéma (l'image dans le README)
- **Insister sur 2 points** :
  - La table `player_competitions` qui matérialise le **many-to-many** entre joueurs et compétitions
  - La table `scouting_results` qui est **générée par le pipeline Python** (pas créée à la main)

### 3. Démo du dashboard (1 min 30)
- Ouvrir http://127.0.0.1:8050
- Filtrer sur la Premier League → montrer comment les KPIs et graphiques se mettent à jour (= preuve du callback)
- Zoomer sur le scatter "Perf vs Valeur" : les points en haut à gauche = joueurs très productifs pour peu cher = **pépites**
- Montrer la table top 10 en bas

### 4. Le bout de code qui claque (1 min 30)
**Prends une de ces deux options selon ce qui te parle :**

**Option A — La fonction stockée SQL** (cool pour montrer du SQL avancé) :
```sql
CREATE FUNCTION value_index(p_goals INT, p_assists INT, p_market_value DECIMAL(8,2))
RETURNS DECIMAL(8,3)
DETERMINISTIC
BEGIN
    DECLARE v_index DECIMAL(8,3);
    IF p_market_value IS NULL OR p_market_value = 0 THEN
        SET v_index = 0;
    ELSE
        SET v_index = (p_goals + p_assists) / p_market_value;
    END IF;
    RETURN v_index;
END
```
> *"C'est une fonction SQL réutilisable dans n'importe quelle requête : elle calcule le ratio contributions/prix d'un joueur. Plus c'est élevé, plus le joueur est sous-évalué."*

**Option B — L'algo de scoring Python** (cool pour montrer la logique data) :
```python
def score_dimension(series, ascending=True, bins=5):
    """Convertit une série en score de 1 à 5 par quintiles."""
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, q=bins, labels=range(1, bins + 1)).astype(int)

df["score_performance"] = score_dimension(df["perf_raw"])
df["score_potential"]   = score_dimension(-df["age"])      # jeune = mieux
df["score_value"]       = score_dimension(df["goal_contributions"] / df["market_value_meur"])

df["scouting_score"] = df["score_performance"] + df["score_potential"] + df["score_value"]
```
> *"C'est inspiré de la logique RFM en marketing : 3 dimensions (Performance / Potential / Value), chacune notée sur 5 par quintile, puis sommées. Ça donne un score sur 15 qui priorise les pépites jeunes et performantes par rapport à leur prix."*

### 5. Conclusion (30s)
> "Le projet coche toutes les cases du cahier des charges : 7 tables, many-to-many, vue, fonction stockée, jointures multi-tables, sous-requêtes, CTE, enrichissement API, algorithme marketing, dashboard interactif. Et surtout, il répond à une vraie problématique business du foot moderne."

---

## ❓ Questions probables et réponses

**"Pourquoi tu n'as pas pris un dataset Kaggle direct ?"**
> "J'ai voulu maîtriser la structure des données pour bien illustrer les notions du cours (many-to-many, contraintes…). Le dataset est inspiré des structures Kaggle classiques (FIFA, Transfermarkt) mais généré pour avoir un volume cohérent dans chaque table."

**"Ton algo est-il un vrai RFM ?"**
> "Non, c'est un RFM **adapté** au foot : j'ai gardé la logique de scoring multi-critères par quintile, mais les 3 dimensions sont Performance, Potential, Value au lieu de Récence, Fréquence, Montant. C'est la même structure, mais appliquée au scouting plutôt qu'à la fidélisation client."

**"Pourquoi REST Countries et pas une API foot ?"**
> "Les API foot sérieuses (API-Football, Transfermarkt) sont payantes ou rate-limitées. REST Countries est gratuite, fiable, et permet d'enrichir avec une info pertinente : la zone géographique du joueur, ce qui ouvre une analyse marché par continent."

**"Comment tu garantis que l'algo donne de bons résultats ?"**
> "Honnêtement, sur un dataset synthétique je ne peux pas garantir la pertinence métier. Mais la **logique** du scoring est solide : un joueur jeune avec beaucoup de buts/assists pour peu de millions sera toujours mis en avant. Sur des données réelles Transfermarkt, l'algo identifierait des profils type Wirtz ou Yamal."

---

## 🚨 Le truc à NE PAS oublier

**Le `.env` n'est PAS dans le repo** (c'est l'avertissement gras du sujet : "Ne pas committer votre mot de passe MySQL").
Le `.gitignore` est déjà configuré pour l'exclure. **Tu dois juste créer ton `.env` localement avec ton vrai mot de passe.**

---

Bon courage pour la prés', t'as tout ce qu'il faut 💪
