"""Étape 2 - Transform : nettoyer les ventes avec Spark et calculer le prix au m²."""

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from dvf import config

MAISON, APPARTEMENT, LOCAL_COMMERCIAL = "1", "2", "4"
SURFACE_MIN = 9  # m²
PRIX_M2_MIN = 500  # €/m² : en dessous, vente atypique
PRIX_M2_MAX = 30000  # €/m² : au-dessus, vente atypique ou erreur de saisie


def creer_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("pipeline-dvf")
        .master("local[2]")
        .config("spark.driver.memory", "1g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )


def nettoyer_ventes(brut: DataFrame, departement: str) -> DataFrame:
    """Garde une ligne par vente d'un seul logement (maison ou appartement).

    Dans DVF, une vente occupe plusieurs lignes (logement, cave, terrain...) et
    le prix TOTAL est répété sur chacune. Diviser ce prix par la surface d'une
    seule ligne serait faux dès que la vente contient plusieurs logements :
    on écarte donc ces ventes.
    """
    ventes = brut.filter(
        (F.col("code_departement") == departement)
        & (F.col("nature_mutation") == "Vente")
    )

    # Un même logement peut être répété, une fois par nature de terrain.
    locaux = ventes.filter(
        F.col("code_type_local").isin(MAISON, APPARTEMENT, LOCAL_COMMERCIAL)
    ).dropDuplicates(
        [
            "id_mutation",
            "id_parcelle",
            "code_type_local",
            "lot1_numero",
            "surface_reelle_bati",
            "nombre_pieces_principales",
        ]
    )

    # Ventes simples : un seul local, une seule disposition.
    un_seul_local = (
        locaux.groupBy("id_mutation").count().filter("count = 1").select("id_mutation")
    )
    une_disposition = (
        ventes.groupBy("id_mutation")
        .agg(F.countDistinct("numero_disposition").alias("nb"))
        .filter("nb = 1")
        .select("id_mutation")
    )

    return (
        locaux.join(un_seul_local, "id_mutation")
        .join(une_disposition, "id_mutation")
        .filter(F.col("code_type_local").isin(MAISON, APPARTEMENT))
        .select(
            "id_mutation",
            F.to_date("date_mutation").alias("date_vente"),
            F.year(F.to_date("date_mutation")).alias("annee"),
            F.col("code_departement").alias("departement"),
            "code_commune",
            "nom_commune",
            "code_postal",
            "type_local",
            F.col("valeur_fonciere").cast("double").alias("prix"),
            F.col("surface_reelle_bati").cast("double").alias("surface"),
            F.col("nombre_pieces_principales").cast("int").alias("nb_pieces"),
            F.col("longitude").cast("double").alias("longitude"),
            F.col("latitude").cast("double").alias("latitude"),
        )
        .filter((F.col("prix") > 0) & (F.col("surface") >= SURFACE_MIN))
        .withColumn("prix_m2", F.round(F.col("prix") / F.col("surface"), 2))
        .filter(F.col("prix_m2").between(PRIX_M2_MIN, PRIX_M2_MAX))
    )


def calculer_prix_communes(ventes: DataFrame) -> DataFrame:
    """Prix médian au m² par commune et type de logement."""
    return ventes.groupBy(
        "annee", "departement", "code_commune", "nom_commune", "type_local"
    ).agg(
        F.count("*").alias("nb_ventes"),
        F.round(F.median("prix_m2"), 0).alias("prix_m2_median"),
        F.round(F.median("prix"), 0).alias("prix_median"),
        F.round(F.avg("surface"), 1).alias("surface_moyenne"),
    )


def transformer(chemin_brut: str, departement: str, annee: str = config.ANNEE) -> dict:
    """Lit le CSV brut, écrit deux tables Parquet et renvoie leurs chemins."""
    propre = config.DOSSIER_DONNEES / "propre" / f"{annee}_{departement}"
    chemins = {
        "ventes": str(propre / "ventes"),
        "prix_communes": str(propre / "prix_communes"),
    }

    spark = creer_spark()
    try:
        # Tout est lu en texte : "01234" ne doit pas devenir 1234.
        brut = spark.read.option("header", True).csv(chemin_brut)
        ventes = nettoyer_ventes(brut, departement).cache()
        ventes.write.mode("overwrite").parquet(chemins["ventes"])
        calculer_prix_communes(ventes).write.mode("overwrite").parquet(
            chemins["prix_communes"]
        )
        print(
            f"Lignes brutes lues : {brut.count()} | ventes gardées : {ventes.count()}"
        )
    finally:
        spark.stop()
    return chemins
