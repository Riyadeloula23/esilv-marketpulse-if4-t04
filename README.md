# MarketPulse — IF4-T04

ESILV IF4-T04 | MarketPulse V2.0 – Comparative financial market analysis with Python, Dash, Plotly and GitHub Actions.

## Growth vs Value

Comparaison sur un an de Tesla (TSLA), Berkshire Hathaway classe B (BRK-B) et du S&P 500 (^GSPC). Choix proposé par l'équipe, en attente de validation pédagogique.

- [Cahier des charges initial](docs/PROJECT_SCOPE.md)
- [Backlog GitHub](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues)

**État du projet : M0 — cadrage en cours.** Les commandes de lancement et de test seront documentées après la mise en place de l'environnement et de l'application.

## Installation sans Codespaces

### Prérequis

- Git
- Python 3.12
- Terminal Linux ou Ubuntu via WSL2
- Connexion Internet pour installer les dépendances

### Installation

Depuis la racine du dépôt :

    bash scripts/setup.sh

Le script crée un environnement virtuel local et installe
les bibliothèques déclarées dans requirements.txt.

### Vérification

    bash scripts/check.sh

Ce script contrôle la qualité du code, son formatage
et exécute les tests automatisés avec Pytest.

L'éditeur github.dev peut servir à modifier les fichiers,
mais l'exécution Python et Dash nécessite un environnement
local ou un environnement d'exécution adapté.
