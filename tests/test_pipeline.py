"""Tests sur de petites données inventées : une règle métier par test."""

import pandas as pd
import pytest

from dvf.quality import verifier_ventes
from dvf.transform import calculer_prix_communes, creer_spark, nettoyer_ventes

COLONNES = [
    "id_mutation",
    "date_mutation",
    "numero_disposition",
    "nature_mutation",
    "valeur_fonciere",
    "code_postal",
    "code_commune",
    "nom_commune",
    "code_departement",
    "id_parcelle",
    "lot1_numero",
    "code_type_local",
    "type_local",
    "surface_reelle_bati",
    "nombre_pieces_principales",
    "longitude",
    "latitude",
]


def ligne(**valeurs):
    base = {
        "id_mutation": "V1",
        "date_mutation": "2025-03-10",
        "numero_disposition": "000001",
        "nature_mutation": "Vente",
        "valeur_fonciere": "200000",
        "code_postal": "94000",
        "code_commune": "94028",
        "nom_commune": "Créteil",
        "code_departement": "94",
        "id_parcelle": "P1",
        "lot1_numero": "1",
        "code_type_local": "2",
        "type_local": "Appartement",
        "surface_reelle_bati": "50",
        "nombre_pieces_principales": "2",
        "longitude": "2.45",
        "latitude": "48.79",
    }
    return tuple({**base, **valeurs}[c] for c in COLONNES)


@pytest.fixture(scope="session")
def spark():
    session = creer_spark()
    yield session
    session.stop()


def nettoyer(spark, *lignes):
    schema = ", ".join(f"{c} string" for c in COLONNES)
    return nettoyer_ventes(spark.createDataFrame(list(lignes), schema), "94").collect()


def test_calcule_le_prix_au_m2(spark):
    resultat = nettoyer(spark, ligne())
    assert len(resultat) == 1
    assert resultat[0].prix_m2 == 4000


def test_logement_repete_compte_une_seule_fois(spark):
    assert len(nettoyer(spark, ligne(), ligne())) == 1


def test_une_cave_ne_bloque_pas_la_vente(spark):
    cave = ligne(code_type_local="3", type_local="Dépendance", surface_reelle_bati=None)
    assert len(nettoyer(spark, ligne(), cave)) == 1


def test_ecarte_les_ventes_de_plusieurs_logements(spark):
    assert nettoyer(spark, ligne(), ligne(lot1_numero="2")) == []


@pytest.mark.parametrize(
    "anomalie",
    [
        {"nature_mutation": "Echange"},
        {"code_departement": "75"},
        {"valeur_fonciere": None},
        {"surface_reelle_bati": "5"},
        {"valeur_fonciere": "1"},
    ],
)
def test_ecarte_les_ventes_inutilisables(spark, anomalie):
    assert nettoyer(spark, ligne(**anomalie)) == []


def test_mediane_par_commune(spark):
    schema = ", ".join(f"{c} string" for c in COLONNES)
    lignes = [
        ligne(id_mutation=f"V{i}", valeur_fonciere=str(p))
        for i, p in enumerate([100000, 200000, 900000])
    ]
    ventes = nettoyer_ventes(spark.createDataFrame(lignes, schema), "94")
    commune = calculer_prix_communes(ventes).collect()[0]
    assert (commune.nb_ventes, commune.prix_m2_median) == (3, 4000)


def test_controle_qualite_detecte_les_doublons():
    vente = {
        "id_mutation": "V1",
        "date_vente": "2025-03-10",
        "code_commune": "94028",
        "prix": 200000,
        "surface": 50,
        "prix_m2": 4000,
    }
    assert verifier_ventes(pd.DataFrame([vente])) == []
    assert verifier_ventes(pd.DataFrame([vente, vente])) == [
        "des ventes sont en double"
    ]
