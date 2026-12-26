"""DAG Airflow : extract -> transform -> controle_qualite -> load, par département."""
from datetime import datetime, timedelta

from airflow.sdk import dag, task

from dvf import config


@dag(
    dag_id="pipeline_dvf",
    description="Ventes immobilières publiques (DVF) vers PostgreSQL",
    schedule="0 6 1 5,11 *",  # DVF est mis à jour en avril et en octobre
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,  # une tâche à la fois, pour tourner sur un PC portable
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
    tags=["dvf", "spark", "postgresql"],
)
def pipeline_dvf():
    # Les imports lourds sont dans les tâches : Airflow relit ce fichier en boucle.
    @task
    def extract(departement: str) -> dict:
        from dvf.extract import extraire
        return {"departement": departement, "brut": extraire(departement)}

    @task
    def transform(lot: dict) -> dict:
        from dvf.transform import transformer
        return {**lot, "chemins": transformer(lot["brut"], lot["departement"])}

    @task(retries=0)
    def controle_qualite(lot: dict) -> dict:
        from dvf.quality import controler
        controler(lot["chemins"])
        return lot

    @task
    def load(lot: dict) -> int:
        from dvf.load import charger
        return charger(lot["chemins"], lot["departement"])

    # expand : Airflow crée une tâche par département de la liste.
    bruts = extract.expand(departement=config.DEPARTEMENTS)
    propres = transform.expand(lot=bruts)
    verifies = controle_qualite.expand(lot=propres)
    load.expand(lot=verifies)


pipeline_dvf()
