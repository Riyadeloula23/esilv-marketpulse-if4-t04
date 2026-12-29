# MarketPulse — Dossier de preuves

## Livrables

- [Dossier de preuves PDF](MarketPulse-Preuves.pdf)
- [Présentation PowerPoint](MarketPulse_Presentation.pptx)
- [Code source v1.0.1](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/tree/v1.0.1)
- [Cahier des charges](PROJECT_SCOPE.md)

Les documents décrivent l'état du projet au moment de la livraison v1.0.1 (29 décembre 2026).
Les captures sont conservées en annexe. Le tag d'origine reste inchangé.

## Équipe IF4-T04

- Riyad : architecture, dashboard, CI/CD et intégration.
- Armand Capitini : données et calculs financiers.
- Jaafar Chagaf : installation, fixtures, tests et documentation.

## Traçabilité des contributions

| Pull Request | Contribution |
|---|---|
| #3 | Cadrage du projet |
| #17 | Architecture |
| #18 | Intégration continue |
| #19 | Versionnement |
| #20 | Dashboard interactif |
| #21 | Acquisition Yahoo Finance |
| #22 | Installation et dépendances |
| #23 | Indicateurs financiers |
| #24 et #26 | Nettoyage et intégration |
| #25 | Indicateurs de risque |
| #27 | Fixtures et tests complémentaires |
| #28 | Documentation |

## Vérifications effectuées

- Branche dashboard : 93 tests et 4 sous-tests réussis.
- Branche fixtures : 81 tests et 4 sous-tests réussis.
- Branche documentation : 77 tests et 4 sous-tests réussis.
- Ruff : contrôles locaux réussis sur ces branches.
- CI GitHub : contrôles réussis pour les PR #19 et #20.

Ces résultats concernent des branches distinctes et ne
constituent pas encore une validation de la version finale.

## Preuves GitHub

- Issues : https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues
- Pull Requests : https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pulls
- CI : https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/actions

## Validation de la version v1.0.1

- Les 14 pull requests de réalisation étaient fusionnées au moment de la création du tag.
- Installation depuis un clone propre, démonstration en modes réel et synthétique et export CSV confirmés par Riyad.
- Ruff et Pytest sur main : 97 tests et 4 sous-tests réussis, 25 fichiers formatés.
- CI finale : [exécution n°33](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/actions/runs/52501465209).
- Versionnement : [exécution de création du tag](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/actions/runs/52501674828).
- Tag [v1.0.1](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/tree/v1.0.1) sur le commit `8918cda11ad903e671e35006320c39db318a5bba`.
- Validation pédagogique à confirmer (issue #2).

## Contributions individuelles et revues

| Membre | Contribution représentative | Vérification | Revue indépendante effectuée |
|---|---|---|---|
| Riyad | [PR #20](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/20) : intégration des données et des calculs dans Dash, interactions et export CSV. | Dashboard, tests locaux et CI. | [Revue des métriques #23](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/23#pullrequestreview-6538888073) |
| Armand Capitini | [PR #23](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/23) et [PR #25](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/25) : rendements, performances, volatilité et drawdown. | Cas unitaires à résultats calculés à la main. | [Revue des fixtures #27](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/27#pullrequestreview-6543390199) |
| Jaafar Chagaf | [PR #27](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/27) et [PR #28](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/28) : tests hors ligne et guide de lancement. | Tests CSV de valeurs manquantes et invalides, contrôles de pipeline et CI. | [Revue du dashboard #20](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/pull/20#pullrequestreview-6543317376) |

## Captures d'écran

- [Cours reels](captures/01-cours-reels.webp)
- [Performance](captures/02-performance.webp)
- [Demonstration](captures/03-demonstration.webp)
- [Pull requests](captures/04-pull-requests.webp)
- [Contributeurs](captures/05-contributeurs.webp)
- [Ci initiale](captures/06-ci-initiale.webp)
- [Ci integration](captures/07-ci-integration.webp)
- [Ci dashboard](captures/08-ci-dashboard.webp)
- [Ci finale](captures/09-ci-finale.webp)
- [Tags](captures/10-tags.webp)
- [Commit](captures/11-commit.webp)
- [Tests](captures/12-tests.webp)

## Reproduction du projet

Depuis un clone du dépôt :

```bash
git checkout v1.0.1
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/check.sh
python -m src.app.production
```

Ouvrir http://127.0.0.1:8050 depuis le navigateur local.
Le mode de démonstration synthétique fonctionne sans accès à Yahoo Finance.

## Démonstration

1. Présenter les trois instruments et la question Growth vs Value.
2. Montrer les deux sources de données et leur provenance, puis les filtres et l'export.
3. Expliquer le calcul des rendements, de la volatilité et du drawdown.
4. Montrer la CI, les contributions et le tag.
5. Présenter les limites : deux actions ne représentent pas l'ensemble des styles de gestion, et l'indice de prix ne réinvestit pas les dividendes.
