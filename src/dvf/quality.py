"""Étape 3 - Contrôles qualité : on bloque le chargement si les données sont mauvaises."""
import pandas as pd


def verifier_ventes(ventes: pd.DataFrame) -> list[str]:
    """Renvoie la liste des problèmes trouvés (vide si tout va bien)."""
    if ventes.empty:
        return ["aucune vente"]
    problemes = []
    if ventes["id_mutation"].duplicated().any():
        problemes.append("des ventes sont en double")
    for colonne in ["id_mutation", "date_vente", "code_commune", "prix", "surface", "prix_m2"]:
        nb_vides = int(ventes[colonne].isna().sum())
        if nb_vides:
            problemes.append(f"{nb_vides} valeurs vides dans {colonne}")
    if (ventes["prix_m2"] <= 0).any():
        problemes.append("des prix au m² sont négatifs ou nuls")
    return problemes


def controler(chemins: dict) -> dict:
    ventes = pd.read_parquet(chemins["ventes"])
    problemes = verifier_ventes(ventes)
    if problemes:
        raise ValueError("Contrôle qualité en échec : " + " ; ".join(problemes))
    print(f"Contrôle qualité réussi sur {len(ventes)} ventes")
    return chemins
