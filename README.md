# Uber ou Lyft à Boston : combien coûtera la course ?

Projet final de machine learning. À partir de 637 976 prix relevés à Boston fin 2018, un modèle estime le prix d'une course Uber ou Lyft **avant** la commande.

**[Essayer le site](https://23002su.github.io/uber-lyft-boston/)** · **[Voir le notebook exécuté sur Kaggle](https://www.kaggle.com/code/hafsatoon/uber-ou-lyft-boston-pr-diction-du-prix)**

[![Aperçu du site](apercu_site.png)](https://23002su.github.io/uber-lyft-boston/)

## Résultats

| Modèle | Erreur moyenne sur le test (USD) | R² |
| --- | --- | --- |
| Prix moyen (référence) | 7,54 | 0,000 |
| Prix médian par offre (référence) | 3,02 | 0,758 |
| Ridge | 1,59 | 0,916 |
| Arbre de décision | 1,38 | 0,928 |
| Gradient boosting | 1,36 | 0,929 |
| **Forêt aléatoire (retenue)** | **1,36** | **0,929** |

- **Ce qui fait le prix :** l'offre choisie, puis la distance. La météo et l'heure n'ont presque pas d'effet.
- **Uber ou Lyft :** à trajet égal, Lyft est moins cher en partagé et en XL, Uber dans les gammes premium. En standard, les prix se valent.
- **Fiabilité :** le prix réel tombe dans la fourchette annoncée 79,9 % du temps, pour un objectif de 80 %.

![Prix moyen prédit pour les mêmes trajets](figure_uber_lyft.png)

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `uber_lyft_boston_prediction_prix.ipynb` | Le notebook complet, sans les sorties (elles sont visibles sur Kaggle) |
| `index.html`, `grid.json` | Le site et les prix calculés par le modèle |
| `app.py`, `modele_prix.joblib`, `requirements.txt` | L'application Streamlit et le modèle entraîné |

## Lancer l'application Streamlit

Avec Python 3.13 :

```
pip install -r requirements.txt
streamlit run app.py
```

## Relancer le notebook

Le plus simple est d'ouvrir le notebook sur Kaggle. En local, télécharger `rideshare_kaggle.csv` depuis la page des données et le placer à côté du notebook.

## Limites

Les données couvrent 17 jours de fin 2018 et 12 quartiers. Les prix sont des estimations, et la majoration en cas de forte demande n'est jamais enregistrée pour Uber.

Données : [Uber and Lyft Dataset Boston, MA](https://www.kaggle.com/datasets/brllrb/uber-and-lyft-dataset-boston-ma) (Kaggle). Projet pédagogique, sans lien avec Uber ni Lyft.
