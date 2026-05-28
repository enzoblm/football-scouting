-- =====================================================================
-- PROJET FINAL ALGO & BDD - INSEEC MSc2 Manager Data Marketing
-- Sujet : Scouting & valorisation des joueurs de football
-- Auteur : Enzo
-- =====================================================================
-- Ce script :
--   1. Crée la base de données 'football_scouting'
--   2. Crée 6 tables avec contraintes (FOREIGN KEY, NOT NULL, UNIQUE)
--   3. Insère les données depuis les CSV (via LOAD DATA, voir README)
--   4. Définit 1 VUE (CREATE VIEW)
--   5. Définit 1 FONCTION stockée (CREATE FUNCTION)
--   6. Contient 5+ requêtes SELECT d'exemple en bas de fichier
-- =====================================================================

DROP DATABASE IF EXISTS football_scouting;
CREATE DATABASE football_scouting CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE football_scouting;

-- =====================================================================
-- PARTIE 1 : CRÉATION DES TABLES
-- =====================================================================

-- ---------------------------------------------------------------------
-- Table 1 : leagues (championnats)
-- ---------------------------------------------------------------------
CREATE TABLE leagues (
    league_id   INT PRIMARY KEY,
    name        VARCHAR(80)  NOT NULL UNIQUE,    -- NOT NULL + UNIQUE
    country     VARCHAR(50)  NOT NULL,
    tier        INT          NOT NULL DEFAULT 1
);

-- ---------------------------------------------------------------------
-- Table 2 : clubs
-- ---------------------------------------------------------------------
CREATE TABLE clubs (
    club_id         INT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    league_id       INT          NOT NULL,
    city            VARCHAR(80),
    club_value_meur DECIMAL(8,2),
    CONSTRAINT fk_clubs_league
        FOREIGN KEY (league_id) REFERENCES leagues(league_id)  -- FOREIGN KEY
);

-- ---------------------------------------------------------------------
-- Table 3 : players
-- ---------------------------------------------------------------------
CREATE TABLE players (
    player_id         INT PRIMARY KEY,
    full_name         VARCHAR(120) NOT NULL,
    nationality       VARCHAR(60)  NOT NULL,
    age               INT          NOT NULL,
    position          ENUM('GK','DF','MF','FW') NOT NULL,
    height_cm         INT,
    club_id           INT          NOT NULL,
    market_value_meur DECIMAL(8,2) NOT NULL,
    contract_end      INT,
    CONSTRAINT fk_players_club
        FOREIGN KEY (club_id) REFERENCES clubs(club_id)
);

-- ---------------------------------------------------------------------
-- Table 4 : performances (1-to-1 avec players pour la saison)
-- ---------------------------------------------------------------------
CREATE TABLE performances (
    perf_id         INT PRIMARY KEY,
    player_id       INT          NOT NULL,
    season          VARCHAR(10)  NOT NULL,
    matches         INT          NOT NULL,
    minutes         INT          NOT NULL,
    goals           INT          NOT NULL DEFAULT 0,
    assists         INT          NOT NULL DEFAULT 0,
    yellow_cards    INT          NOT NULL DEFAULT 0,
    red_cards       INT          NOT NULL DEFAULT 0,
    pass_accuracy   DECIMAL(5,2),
    CONSTRAINT fk_perf_player
        FOREIGN KEY (player_id) REFERENCES players(player_id)
);

-- ---------------------------------------------------------------------
-- Table 5 : competitions
-- ---------------------------------------------------------------------
CREATE TABLE competitions (
    competition_id  INT PRIMARY KEY,
    name            VARCHAR(80)  NOT NULL UNIQUE,
    region          VARCHAR(40)  NOT NULL,
    type            ENUM('Club','Selection') NOT NULL
);

-- ---------------------------------------------------------------------
-- Table 6 : player_competitions (table de liaison MANY-TO-MANY)
-- ---------------------------------------------------------------------
CREATE TABLE player_competitions (
    player_id       INT NOT NULL,
    competition_id  INT NOT NULL,
    matches_in_comp INT NOT NULL DEFAULT 0,
    goals_in_comp   INT NOT NULL DEFAULT 0,
    PRIMARY KEY (player_id, competition_id),
    CONSTRAINT fk_pc_player
        FOREIGN KEY (player_id) REFERENCES players(player_id),
    CONSTRAINT fk_pc_competition
        FOREIGN KEY (competition_id) REFERENCES competitions(competition_id)
);

-- =====================================================================
-- PARTIE 2 : INSERTION DES DONNÉES
-- =====================================================================
-- Note : les INSERT ci-dessous sont générés par le script Python
--        02_load_to_mysql.py qui lit les CSV et peuple la base.
-- Pour charger manuellement via la console MySQL, voir README.
-- =====================================================================

-- =====================================================================
-- PARTIE 3 : VUE (CREATE VIEW)
-- =====================================================================
-- Vue qui consolide les infos joueur + club + ligue + stats saison.
-- Très pratique pour le dashboard et les analyses marketing.
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW v_player_full AS
SELECT
    p.player_id,
    p.full_name,
    p.nationality,
    p.age,
    p.position,
    p.market_value_meur,
    p.contract_end,
    c.name        AS club_name,
    c.city        AS club_city,
    l.name        AS league_name,
    l.country     AS league_country,
    perf.matches,
    perf.goals,
    perf.assists,
    perf.pass_accuracy,
    (perf.goals + perf.assists)                     AS goal_contributions,
    ROUND(perf.minutes / NULLIF(perf.matches, 0), 1) AS avg_minutes_per_match
FROM players p
JOIN clubs        c    ON p.club_id    = c.club_id
JOIN leagues      l    ON c.league_id  = l.league_id
JOIN performances perf ON perf.player_id = p.player_id;

-- =====================================================================
-- PARTIE 4 : FONCTION STOCKÉE (CREATE FUNCTION)
-- =====================================================================
-- Fonction qui calcule un "indice de valeur" : performance / prix.
-- Un joueur avec un fort goal_contributions et une faible valeur
-- aura un indice élevé => il est sous-évalué => intéressant à scouter.
-- ---------------------------------------------------------------------
DELIMITER //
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
END //
DELIMITER ;

-- =====================================================================
-- PARTIE 5 : REQUÊTES SELECT D'EXEMPLE (au moins 5 différentes)
-- =====================================================================

-- REQUETE 1 : WHERE + ORDER BY + LIMIT
-- Top 10 des joueurs les plus chers de moins de 24 ans
SELECT full_name, age, position, market_value_meur
FROM players
WHERE age < 24
ORDER BY market_value_meur DESC
LIMIT 10;

-- REQUETE 2 : GROUP BY + HAVING + ORDER BY
-- Nationalités qui comptent au moins 5 joueurs, triées par valeur moyenne
SELECT
    nationality,
    COUNT(*)                       AS nb_players,
    ROUND(AVG(market_value_meur),1) AS avg_value_meur
FROM players
GROUP BY nationality
HAVING COUNT(*) >= 5
ORDER BY avg_value_meur DESC;

-- REQUETE 3 : JOINTURE SUR 3 TABLES + WHERE
-- Tous les attaquants de Premier League avec leurs stats
SELECT
    p.full_name,
    c.name        AS club,
    perf.goals,
    perf.assists,
    p.market_value_meur
FROM players p
JOIN clubs        c    ON p.club_id    = c.club_id
JOIN leagues      l    ON c.league_id  = l.league_id
JOIN performances perf ON perf.player_id = p.player_id
WHERE p.position = 'FW'
  AND l.name = 'Premier League'
ORDER BY perf.goals DESC;

-- REQUETE 4 : SOUS-REQUETE (joueurs au-dessus de la moyenne de leur poste)
SELECT
    p.full_name,
    p.position,
    p.market_value_meur
FROM players p
WHERE p.market_value_meur > (
    SELECT AVG(market_value_meur)
    FROM players p2
    WHERE p2.position = p.position
)
ORDER BY p.position, p.market_value_meur DESC;

-- REQUETE 5 : CTE (Common Table Expression) + jointure 4 tables
-- Top 5 buteurs par championnat
WITH ranked_scorers AS (
    SELECT
        l.name AS league_name,
        p.full_name,
        perf.goals,
        RANK() OVER (PARTITION BY l.league_id ORDER BY perf.goals DESC) AS rk
    FROM players p
    JOIN clubs c          ON p.club_id    = c.club_id
    JOIN leagues l        ON c.league_id  = l.league_id
    JOIN performances perf ON perf.player_id = p.player_id
)
SELECT league_name, full_name, goals
FROM ranked_scorers
WHERE rk <= 5
ORDER BY league_name, goals DESC;

-- REQUETE 6 : utilisation de la fonction stockée value_index
-- Top 15 des joueurs au meilleur rapport perf / valeur
SELECT
    p.full_name,
    p.position,
    p.market_value_meur,
    perf.goals,
    perf.assists,
    value_index(perf.goals, perf.assists, p.market_value_meur) AS val_idx
FROM players p
JOIN performances perf ON perf.player_id = p.player_id
WHERE p.market_value_meur > 1
ORDER BY val_idx DESC
LIMIT 15;

-- REQUETE 7 : utilisation de la VUE + agrégation par compétition
-- Combien de joueurs de chaque ligue participent à la Champions League ?
SELECT
    v.league_name,
    COUNT(DISTINCT v.player_id) AS nb_ucl_players,
    ROUND(AVG(v.market_value_meur),1) AS avg_value
FROM v_player_full v
JOIN player_competitions pc ON pc.player_id = v.player_id
JOIN competitions co        ON co.competition_id = pc.competition_id
WHERE co.name = 'UEFA Champions League'
GROUP BY v.league_name
ORDER BY nb_ucl_players DESC;
