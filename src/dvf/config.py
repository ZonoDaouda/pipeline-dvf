"""Réglages du pipeline, lus dans les variables d'environnement."""
import os
from pathlib import Path

ANNEE = os.getenv("DVF_ANNEE", "2025")
DEPARTEMENTS = [d.strip() for d in os.getenv("DVF_DEPARTEMENTS", "94").split(",") if d.strip()]
URL_BASE = os.getenv("DVF_URL_BASE", "https://files.data.gouv.fr/geo-dvf/latest/csv")
DOSSIER_DONNEES = Path(os.getenv("DVF_DOSSIER_DONNEES", "data"))


def parametres_postgres() -> dict:
    return {
        "host": os.getenv("PG_HOST", "localhost"),
        "port": int(os.getenv("PG_PORT", "5433")),
        "dbname": os.getenv("PG_DB", "dvf"),
        "user": os.getenv("PG_USER", "dvf"),
        "password": os.getenv("PG_PASSWORD", "dvf"),
    }
