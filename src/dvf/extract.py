"""Étape 1 - Extract : télécharger le fichier brut des ventes immobilières."""
import shutil
from pathlib import Path

import requests

from dvf import config


def _telecharger(url: str, destination: Path) -> bool:
    """Télécharge url. Renvoie False si le fichier n'existe pas (404)."""
    temporaire = destination.with_suffix(".partiel")
    with requests.get(url, stream=True, timeout=60) as reponse:
        if reponse.status_code == 404:
            return False
        reponse.raise_for_status()
        with open(temporaire, "wb") as fichier:
            for morceau in reponse.iter_content(chunk_size=1024 * 1024):
                fichier.write(morceau)
    # On ne donne le nom définitif qu'à un fichier complet.
    shutil.move(temporaire, destination)
    return True


def extraire(departement: str, annee: str = config.ANNEE) -> str:
    """Renvoie le chemin du fichier brut contenant les ventes du département."""
    dossier = config.DOSSIER_DONNEES / "brut"
    dossier.mkdir(parents=True, exist_ok=True)

    # Petit fichier du département s'il existe, sinon fichier France entière
    # (plus de 100 Mo) : le filtre sur le département se fait dans transform.py.
    candidats = [
        (f"{config.URL_BASE}/{annee}/departements/{departement}.csv.gz",
         dossier / f"dvf_{annee}_{departement}.csv.gz"),
        (f"{config.URL_BASE}/{annee}/full.csv.gz",
         dossier / f"dvf_{annee}_france.csv.gz"),
    ]
    for url, destination in candidats:
        if destination.exists():
            print(f"Déjà téléchargé : {destination}")
            return str(destination)
        print(f"Téléchargement : {url}")
        if _telecharger(url, destination):
            return str(destination)
    raise FileNotFoundError(f"Aucun fichier DVF trouvé pour {departement} en {annee}")
