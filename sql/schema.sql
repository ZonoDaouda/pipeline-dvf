CREATE TABLE IF NOT EXISTS ventes (
    id_mutation   TEXT PRIMARY KEY,
    date_vente    DATE NOT NULL,
    annee         INTEGER NOT NULL,
    departement   TEXT NOT NULL,
    code_commune  TEXT NOT NULL,
    nom_commune   TEXT,
    code_postal   TEXT,
    type_local    TEXT NOT NULL,
    prix          NUMERIC(14, 2) NOT NULL,
    surface       NUMERIC(10, 2) NOT NULL,
    nb_pieces     INTEGER,
    longitude     DOUBLE PRECISION,
    latitude      DOUBLE PRECISION,
    prix_m2       NUMERIC(10, 2) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ventes_commune ON ventes (code_commune, type_local);

CREATE TABLE IF NOT EXISTS prix_communes (
    annee            INTEGER NOT NULL,
    departement      TEXT NOT NULL,
    code_commune     TEXT NOT NULL,
    nom_commune      TEXT,
    type_local       TEXT NOT NULL,
    nb_ventes        INTEGER NOT NULL,
    prix_m2_median   NUMERIC(10, 0),
    prix_median      NUMERIC(14, 0),
    surface_moyenne  NUMERIC(10, 1),
    PRIMARY KEY (annee, code_commune, type_local)
);
