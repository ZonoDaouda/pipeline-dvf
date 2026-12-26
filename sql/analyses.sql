-- 1. Communes les plus chères pour un appartement (au moins 20 ventes)
SELECT nom_commune, nb_ventes, prix_m2_median
FROM prix_communes
WHERE type_local = 'Appartement' AND nb_ventes >= 20
ORDER BY prix_m2_median DESC
LIMIT 10;

-- 2. Évolution du nombre de ventes et du prix médian, mois par mois
SELECT date_trunc('month', date_vente)::date AS mois,
       count(*) AS nb_ventes,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY prix_m2)::numeric) AS prix_m2_median
FROM ventes
GROUP BY mois
ORDER BY mois;

-- 3. Classement des communes dans leur département (fonction de fenêtrage)
SELECT departement, nom_commune, prix_m2_median,
       rank() OVER (PARTITION BY annee, departement ORDER BY prix_m2_median DESC) AS rang
FROM prix_communes
WHERE type_local = 'Appartement' AND nb_ventes >= 20
ORDER BY departement, rang;


-- 4. Prix à Valenton par type de logement
SELECT type_local, nb_ventes, prix_m2_median
FROM prix_communes
WHERE nom_commune = 'Valenton';

-- 5. Maisons et appartements : nombre de ventes et prix moyen au m²
SELECT type_local,
       count(*) AS nb_ventes,
       round(avg(prix_m2)) AS prix_m2_moyen
FROM ventes
GROUP BY type_local;
