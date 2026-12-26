# Pipeline DVF : prix de l'immobilier en Île-de-France

Pipeline de données qui récupère les ventes immobilières publiques, les nettoie et calcule le prix médian au m² par commune.

**Python · Apache Spark · Apache Airflow · PostgreSQL · Docker · GitHub Actions**

```mermaid
flowchart LR
    A[data.gouv.fr<br>CSV compressé] -->|extract| B[Fichier brut]
    B -->|transform : Spark| C[Parquet]
    C -->|contrôle qualité| D{Données valides ?}
    D -->|oui : load| E[(PostgreSQL)]
    D -->|non| F[Arrêt du pipeline]
```

Airflow enchaîne les étapes, avec une série de tâches par département.

## Lancer le projet

Il faut Docker Desktop.

```bash
docker compose up --build
```

1. Ouvrir Airflow : http://localhost:8080
2. Activer le DAG `pipeline_dvf` : une première exécution démarre.
3. Consulter les résultats dans PostgreSQL : hôte `localhost`, port `5433`, base, utilisateur et mot de passe `dvf`.

Les départements et l'année se règlent dans `docker-compose.yml` (`DVF_DEPARTEMENTS`, `DVF_ANNEE`).

## Choix techniques

- **Prix au m² fiable :** dans DVF, le prix total d'une vente est répété sur chaque ligne (logement, cave, terrain). Le pipeline garde seulement les ventes d'un seul logement.
- **Médiane plutôt que moyenne :** quelques ventes très chères ne faussent pas le résultat.
- **Relance sans doublons :** chaque chargement remplace les données du département et de l'année dans une seule transaction.
- **Contrôle qualité bloquant :** doublons, valeurs vides ou prix négatifs arrêtent le pipeline avant le chargement.

## Organisation

| Dossier | Contenu |
|---|---|
| `dags/` | Le DAG Airflow |
| `src/dvf/` | Extraction, transformation Spark, contrôles, chargement |
| `sql/` | Tables et requêtes d'analyse |
| `tests/` | Tests lancés à chaque push par GitHub Actions |

## Limites

- Les ventes de plusieurs logements sont écartées.
- Les prix inférieurs à 500 €/m² ou supérieurs à 30 000 €/m² sont considérés comme atypiques et exclus.
- DVF ne couvre pas l'Alsace, la Moselle et Mayotte.

## Source

[Demandes de valeurs foncières géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees), DGFiP / Etalab, Licence Ouverte 2.0.
