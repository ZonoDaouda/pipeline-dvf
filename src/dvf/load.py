"""Étape 4 - Load : charger les tables propres dans PostgreSQL."""
import io
from pathlib import Path

import pandas as pd
import psycopg2

from dvf import config

SCHEMA_SQL = Path(__file__).resolve().parents[2] / "sql" / "schema.sql"


def _copier(curseur, table: str, donnees: pd.DataFrame) -> None:
    """COPY : la méthode de chargement en masse de PostgreSQL."""
    tampon = io.StringIO()
    donnees.to_csv(tampon, index=False, header=False)
    tampon.seek(0)
    colonnes = ", ".join(donnees.columns)
    curseur.copy_expert(f"COPY {table} ({colonnes}) FROM STDIN WITH (FORMAT csv)", tampon)


def charger(chemins: dict, departement: str, annee: str = config.ANNEE) -> int:
    """Remplace les données du département et de l'année. Renvoie le nombre de ventes.

    Le pipeline est idempotent : le relancer ne crée pas de doublons, car on
    supprime puis on recharge dans une seule transaction.
    """
    tables = {nom: pd.read_parquet(chemin) for nom, chemin in chemins.items()}
    tables["ventes"]["nb_pieces"] = tables["ventes"]["nb_pieces"].astype("Int64")

    connexion = psycopg2.connect(**config.parametres_postgres())
    try:
        with connexion, connexion.cursor() as curseur:
            # Verrou : deux chargements simultanés ne créent pas les tables en même temps.
            curseur.execute("SELECT pg_advisory_xact_lock(4242)")
            curseur.execute(SCHEMA_SQL.read_text(encoding="utf-8"))
            for nom, donnees in tables.items():
                curseur.execute(
                    f"DELETE FROM {nom} WHERE departement = %s AND annee = %s",
                    (departement, int(annee)),
                )
                _copier(curseur, nom, donnees)
    finally:
        connexion.close()
    print(f"{len(tables['ventes'])} ventes chargées pour le {departement} en {annee}")
    return len(tables["ventes"])
