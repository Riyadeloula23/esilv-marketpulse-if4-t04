# MarketPulse — ESILV IF4-T04

## Livrables de la version v1.0.1

- [Code source de la version v1.0.1](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/tree/v1.0.1)
- [Présentation PowerPoint (10 diapositives)](docs/MarketPulse_Presentation.pptx)
- [Dossier de preuves PDF (15 pages)](docs/MarketPulse-Preuves.pdf)
- [Contributions, vérifications et captures](docs/EVIDENCE.md)

## Growth vs Value

MarketPulse est un dashboard interactif d'analyse financière
développé avec Python, Dash et Plotly.

| Instrument | Ticker | Catégorie |
|---|---|---|
| Tesla | TSLA | Growth |
| Berkshire Hathaway B | BRK-B | Value |
| S&P 500 | ^GSPC | Benchmark |

## Équipe

- Riyad : architecture, dashboard, CI/CD et intégration.
- Armand Capitini : acquisition, nettoyage et analytics.
- Jaafar Chagaf : installation, fixtures, tests et documentation.

## Prérequis

- Git
- Python 3.12
- Linux ou Ubuntu via WSL2
- Internet pour l'installation et les données réelles

## Installation

```bash
git clone https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04.git
cd esilv-marketpulse-if4-t04
bash scripts/setup.sh
source .venv/bin/activate
```

## Lancement

Depuis la racine du dépôt, après installation des dépendances et activation de l’environnement virtuel :

```bash
python -m src.app.production
```

Ouvrir http://127.0.0.1:8050 dans un navigateur.

## Modes de fonctionnement

- Mode réel : acquisition des cotations via Yahoo Finance.
- Mode démo : données synthétiques reproductibles, clairement
  identifiées et utilisables sans accès au fournisseur.

Une erreur Yahoo Finance ne provoque pas de remplacement
silencieux des données réelles par des données synthétiques.

## Données et méthodologie

Les données sont quotidiennes, sur une période maximale
d'un an. Les actions utilisent les clôtures ajustées et
le S&P 500 utilise les clôtures de l'indice de prix.

Les observations sont alignées sur les dates communes.
Les dates contenant des valeurs invalides ou manquantes
sont exclues sans imputation.

Le S&P 500 utilisé ne réinvestit pas les dividendes.
Cette différence limite la comparabilité des performances.

Yahoo Finance peut présenter des retards, des interruptions
ou des révisions historiques.

## Indicateurs financiers

- Rendement journalier : P(t) / P(t-1) - 1.
- Performance cumulée : P(t) / P(0) - 1.
- Base 100 : 100 * P(t) / P(0).
- Volatilité annualisée : écart-type des rendements
  journaliers multiplié par la racine carrée de 252.
- Maximum drawdown : plus forte baisse relative depuis
  un sommet historique de la période.
- Performance relative : différence de performance
  avec le benchmark, en points de pourcentage.

## Fonctionnalités

- Comparaison interactive des trois instruments.
- Sélection des périodes : 1 an, 6 mois, 3 mois, 1 mois.
- Graphiques en base 100 ou performance cumulée.
- Recalcul des indicateurs selon la période.
- Export CSV.
- Affichage de la provenance et de la qualité des données.

## Tests

```bash
bash scripts/check.sh
```

Les contrôles comprennent Ruff, la vérification du formatage
et les tests pytest. Les tests automatisés utilisent des
données synthétiques et des réponses simulées du fournisseur.

## Dépannage

Si Yahoo Finance est indisponible, vérifier la connexion
Internet ou sélectionner explicitement le mode démo.

Si le port 8050 est occupé :

```bash
ss -ltnp | grep ':8050'
```

Arrêter l'ancienne instance avec Ctrl+C dans son terminal,
puis relancer l'application.

Si les dépendances sont manquantes :

```bash
bash scripts/setup.sh
```

## Collaboration

Chaque contribution passe par une branche dédiée,
une Pull Request, une revue indépendante et les contrôles CI.

La branche main est protégée.

## Documentation complémentaire

- [Cahier des charges](docs/PROJECT_SCOPE.md)
- [Issues GitHub](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues)

Projet pédagogique. Les résultats ne constituent pas
des recommandations d'investissement.
