# MarketPulse — Cahier des charges initial
## Growth vs Value : Tesla & Berkshire Hathaway vs S&P 500

**ESILV — A4 Ingénierie financière — IF4-T04**  
Version 0.1 · 28 décembre 2026 · Cadrage initial proposé par l'équipe · Validation pédagogique en attente.

| Équipe | Responsabilité | Compte GitHub |
|---|---|---|
| Riyad | Référent, dashboard et automatisation | [Riyadeloula23](https://github.com/Riyadeloula23) |
| Armand Capitini | Finance et séries temporelles | [ACAPIT04](https://github.com/ACAPIT04) |
| Jaafar Chagaf | Documentation, Linux et qualité des données manquantes | [Jaafar1234-LM10](https://github.com/Jaafar1234-LM10) |

**Dépôt :** [esilv-marketpulse-if4-t04](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04), dépôt neuf, public, non-fork, branche principale protégée. Invitations envoyées aux deux équipiers ; acceptations à vérifier. Intervenant à identifier et inviter dès que son nom est communiqué. Composition de l'équipe de trois et choix des actifs à confirmer avec l'intervenant (ticket [#2](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/2)).

## 1. Objectif et question financière
Comment se comparent les performances et les profils de risque de Tesla et Berkshire Hathaway par rapport au S&P 500, sur un an et sur une base commune ?

L'étude met en regard deux profils d'entreprises contrastés : Tesla, associée à une stratégie de croissance et d'innovation, et Berkshire Hathaway, associée à une approche d'investissement de long terme et à un portefeuille diversifié. Ces profils constituent des illustrations pédagogiques du thème growth vs value, et non des portefeuilles factoriels purs. L'analyse vise à décrire les performances historiques et le risque constaté, pas à démontrer une causalité ni à recommander un placement.

Public cible : étudiants en finance et lecteurs souhaitant visualiser de manière reproductible une comparaison relative de trois séries.

## 2. Univers financier

| Rôle | Actif | Ticker Yahoo Finance | Marché / univers | Devise |
|---|---|---|---|---|
| Instrument A | Tesla, Inc. | TSLA | Nasdaq, actions américaines | USD |
| Instrument B | Berkshire Hathaway Inc., classe B | BRK-B | NYSE, actions américaines | USD |
| Benchmark | S&P 500 (indice de prix) | ^GSPC | Grandes capitalisations américaines | USD |

Les deux actions appartiennent à l'univers des grandes capitalisations américaines ; le S&P 500 fournit un repère de marché commun, sans être un indice sectoriel ni un portefeuille indépendant des deux titres. Le choix de titres en USD évite une conversion de devises dans le périmètre retenu. AAPL est exclu. Vérifier la disponibilité des trois tickers et faire valider l'univers avant développement. Le choix n'est pas encore validé par l'intervenant.

## 3. Données et qualité

- Source : Yahoo Finance, via le package Python yfinance, sans authentification privée. Bloomberg hors périmètre.
- Fenêtre cible : une année calendaire glissante à la date d'acquisition, avec bornes, fréquence journalière et dernière séance disponible affichées. Conserver la date de récupération ; ne pas assimiler 252 séances à une année civile exacte.
- Prix : utiliser la colonne `Adj Close` de Yahoo Finance pour TSLA et BRK-B (clôtures ajustées) et la colonne `Close` pour le S&P 500 (`^GSPC`, indice de prix). Configurer l'acquisition de façon à conserver ces deux champs et signaler explicitement l'absence d'une colonne attendue, sans substitution silencieuse. Documenter les événements sur titres et la différence entre un titre ajusté et un benchmark de prix, qui ne constitue pas un indice de rendement total.
- Contrôler les symboles, l'ordre chronologique, le type des dates, les duplications, les valeurs manquantes, non numériques, non finies ou non positives. Conserver un diagnostic des observations écartées.
- Aligner les trois séries par intersection des dates valides. Ne pas imputer des cotations manquantes artificiellement. Les jours non cotés ne constituent pas automatiquement une anomalie.
- Vérifier le nombre de points communs, la période réellement couverte et signaler explicitement l'indisponibilité d'une source, d'une série ou un historique insuffisant. Minimum : deux observations de prix communes pour calculer une performance ; trois observations de prix communes pour disposer d'au moins deux rendements et calculer la volatilité annualisée.
- Prévoir des fixtures locales synthétiques et déterministes, des cas de dates désalignées et données manquantes, ainsi qu'un mode de démonstration explicitement identifié **DONNÉES SYNTHÉTIQUES**. Aucun appel fournisseur dans les tests automatisés. Ne jamais présenter la démo comme de l'acquisition réelle et ne pas basculer silencieusement vers celle-ci.

## 4. Analytics financiers

Sur les dates communes, P(j,t) désigne le prix de l'actif j à la date t. Les performances sont calculées sur la même période pour les trois séries.

| Indicateur | Définition | Unité |
|---|---|---|
| Rendement simple | r(j,t) = P(j,t) / P(j,t-1) - 1 | % par séance |
| Performance cumulée | R(j,t) = P(j,t) / P(j,0) - 1 | % |
| Base 100 | B(j,t) = 100 × P(j,t) / P(j,0) | indice |
| Écart relatif | R(j,t) - R(benchmark,t) | points de pourcentage |
| Volatilité annualisée | écart-type empirique des rendements (ddof = 1) × racine(252), avec au moins deux rendements valides | % annuel |
| Drawdown | P(j,t) / max(P(j,s), s ≤ t) - 1 | % |
| Maximum Drawdown | minimum du drawdown sur la fenêtre | % négatif ou nul |

Le premier rendement n'est pas défini. Les calculs de volatilité et drawdown sont des compléments retenus par l'équipe. La volatilité utilise l'écart-type empirique (échantillonnal, corrigé avec un dénominateur n − 1, où n est le nombre de rendements valides), annualisé sur 252 séances ; il s'agit d'une mesure historique et non d'une prévision. Il faut donc au moins trois observations de prix communes dans la fenêtre sélectionnée afin d'obtenir deux rendements valides. Si cette condition n'est pas remplie, afficher N/D pour la volatilité tout en conservant les performances calculables. Afficher également N/D si un autre indicateur ne peut être calculé. Aucun résultat de performance n'est revendiqué à ce stade. À chaque changement de période, recalculer la base 100 et les KPI à partir du premier prix commun de la fenêtre sélectionnée ; les écarts sont en points de pourcentage, pas des ratios.

## 5. Dashboard et interactions

Application Python Dash et Plotly exécutée localement.

- En-tête : trois instruments, tickers, période réelle, fréquence, source et mode de données.
- Graphique central : trois courbes en base 100 avec axes et légende explicites ; option de visualiser la performance cumulée.
- Contrôle interactif de période : un an, six mois, trois mois, un mois, sur l'historique effectivement disponible.
- KPI : performances des trois séries, écarts Tesla/S&P 500 et Berkshire/S&P 500, volatilité et drawdown maximal ; valeurs indéfinies signalées.
- Erreurs lisibles : données manquantes, acquisition impossible, période sans points suffisants. Les données synthétiques restent identifiables.
- Export CSV de la fenêtre affichée envisagé en complément du socle, avec provenance ; à retenir si l'équipe dispose du temps nécessaire.
- Pas de déploiement public, système de trading, prédiction ou conteneurisation imposés.

Schéma fonctionnel : sélection de période/source → normalisation → calculs → graphiques/KPI → affichage des diagnostics.

## 6. Architecture

```text
README.md
requirements.txt
.gitignore
pyproject.toml
src/
  data/            # acquisition, nettoyage et alignement
  analytics/       # rendements, performances et risque
  app/             # interface Dash, figures et interactions
tests/
  fixtures/        # séries synthétiques locales
scripts/           # installation, lancement et vérifications Linux
docs/
  PROJECT_SCOPE.md
  EVIDENCE.md
.github/
  workflows/       # contrôles CI et procédure de release
```

Contrats proposés : la couche data fournit un DataFrame de prix sur index journalier trié, unique, avec trois colonnes TSLA, BRK-B, ^GSPC, numériques et positives, plus provenance/diagnostics. Les fonctions analytics sont pures et n'effectuent aucune acquisition. L'application consomme le contrat de données et les métriques ; les fonctions graphiques et de calcul sont testables indépendamment du serveur.

## 7. Organisation du travail

| Membre | Développement prévu |
|---|---|
| Armand | Yahoo Finance, nettoyage et alignement, rendements, performance cumulée, base 100, écarts au benchmark, volatilité, Maximum Drawdown, pytest financier |
| Riyad | Architecture commune et coordination, Dash, Plotly, sélection de période, KPI, tests du dashboard, GitHub Actions, Ruff, automatisation et versionnement |
| Jaafar | README, documentation des sources, scripts de lancement et installation Linux, dépendances, tests de données manquantes |

Travail commun : cahier des charges, backlog, PR, revues indépendantes, contrôle d'intégration et restitution. Les responsabilités prévues ne constituent pas des preuves de contribution ; chacun produit ou relit réellement une contribution, l'explique et conserve ses liens.

## 8. Backlog initial

Les quinze Issues ont été ouvertes avant le développement des fonctionnalités. Chaque ticket contient son objectif, son développeur et son reviewer distinct, les fichiers prévus, les critères d'acceptation, ses dépendances et un résultat vérifiable. Les tickets nommément attribués à Jaafar seront assignés dans GitHub lorsque ses droits d'écriture seront confirmés.

| Jalon | Issue | Développeur | Reviewer |
|---|---|---|---|
| M0 | [#1 — Cadrage et univers financier](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/1) | Riyad | Armand (revue demandée) ; Jaafar (relecture complémentaire) |
| M0 | [#2 — Validation des instruments et des accès](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/2) | Riyad | Armand |
| M1 | [#4 — Initialiser l’architecture Python et Ruff](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/4) | Riyad | Armand |
| M1 | [#5 — Préparer l’installation et les dépendances sans Codespaces](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/5) | Jaafar | Riyad |
| M2 | [#6 — Acquérir les trois séries Yahoo Finance](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/6) | Armand | Riyad |
| M2 | [#7 — Nettoyer et aligner les séries sur dates communes](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/7) | Armand | Jaafar |
| M2 | [#8 — Créer fixtures et tests des données manquantes](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/8) | Jaafar | Armand |
| M2 | [#9 — Calculer rendements, performances et base 100](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/9) | Armand | Riyad |
| M2 | [#10 — Ajouter volatilité et Maximum Drawdown](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/10) | Armand | Jaafar |
| M3 | [#11 — Construire le dashboard Dash et les figures Plotly](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/11) | Riyad | Armand |
| M3 | [#12 — Ajouter interactions, filtres et tests du dashboard](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/12) | Riyad | Jaafar |
| M3 | [#13 — Documenter les sources et le lancement du dashboard](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/13) | Jaafar | Riyad |
| M4 | [#14 — Configurer GitHub Actions : Ruff et pytest hors ligne](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/14) | Riyad | Armand |
| M4 | [#15 — Vérifier un clone propre et préparer la version de remise](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/15) | Riyad | Jaafar |
| M5 | [#16 — Constituer le dossier de preuves et préparer la défense](https://github.com/Riyadeloula23/esilv-marketpulse-if4-t04/issues/16) | Jaafar + équipe | Riyad |

Pour chaque ticket : Issue → branche depuis main à jour → commits ciblés → PR liée avec `Closes #N` → review technique indépendante → checks requis réussis → merge puis synchronisation. Ne pas travailler directement sur main, ne pas créer de conflits ou de contributions artificiels.

## 9. Installation, tests et CI

- Python 3.12, environnement virtuel et dépendances publiques documentées.
- Terminal Linux ou WSL Ubuntu sur Windows ; pas de Codespaces requis. Si aucun terminal local ne peut être utilisé, github.dev permet l'édition et les PR ; GitHub Actions permet les tests Linux, mais la démonstration Dash locale reste à effectuer sur un poste compatible.
- Commandes cibles depuis un clone propre, après implémentation :

```bash
bash scripts/setup.sh
bash scripts/check.sh
bash scripts/run.sh --demo
```

- Vérifications CI à chaque PR : `ruff check .`, `ruff format --check .`, `pytest -q`. Définir les jobs qualité et tests sur Ubuntu/Python 3.12. Tests déterministes, sans appel Yahoo ni secret.
- Couvrir : données disponibles/absentes, dates différentes, alignement, base initiale 100, rendements et performances sur exemples chiffrés, risque (cas constant et drawdown connu), fonctions de présentation et interactions.
- Version SemVer, tag annoté après intégration validée dans main. Procédure de release manuelle, sans doublons, droits minimaux, modalités à confirmer.
- Aucune commande ou résultat n'est déclaré testé avant l'implémentation réelle.

## 10. Jalons, livrables et preuves

| Jalon | Critère de passage |
|---|---|
| M0 – Spécifications | Cadrage, choix validé, équipe et accès confirmés, Issues créées |
| M1 – Fondations | Dépendances, scripts, architecture et première PR relue |
| M2 – Data & analytics | Trois séries alignées, tests déterministes et conventions financières |
| M3 – Application | Dashboard, interactions, KPI, erreurs et lancement reproductible |
| M4 – Intégration | Ruff, pytest, CI verte, clone propre, revue finale, documentation et version |
| M5 – Défense | Dépôt et liens de preuve réels, démonstration et explications individuelles |

Livrables : dépôt neuf et accessible, application fonctionnelle, README, ce cahier des charges, backlog GitHub, scripts Linux, tests et CI, version identifiable, dossier de preuves (URL vers PR, revues, runs et contributions réelles). PowerPoint facultatif, bonus non supposé. Barème communiqué à titre de proposition : 11 points collectifs et 9 individuels.

## 11. Risques, limites et décisions ouvertes

- Validation pédagogique des actifs et équipe à trois : en attente ; ticket #2.
- Intervenant et accès : à confirmer dès communication.
- Yahoo Finance : disponibilité et couverture variables ; gestion explicite des erreurs et mode démonstration indépendant.
- Différence entre prix ajusté et indice de prix ; pas d'inférence causale ni de stratégie factorielle complète.
- Modalités de release et barème final à confirmer ; les obligations communes priment sur les compléments.
