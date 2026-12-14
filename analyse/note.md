# Note d'écoconception — site et tableau de bord d'Orvane

MOUSSAOUI Tarek, OUDJANE Aldjia — projet GRL-801 — mesures du 11 décembre 2026.

Le site rend le même service qu'avant avec 99 % d'octets en moins à la première visite. Le vérificateur affiche 0 écart.
Les chiffres de cette note viennent de trois sources, toujours citées : l'outil du kit (`outils/mesurer.py`), Lighthouse 12.8.2
et `curl`. Les estimations d'empreinte reposent sur les hypothèses fictives du cadre.

## Mesures

**Conditions.** Première visite sans cache, compression acceptée (`Accept-Encoding: gzip`), site servi par nginx 1.27.5 dans le
laboratoire Docker. Même outil et mêmes conditions avant et après.

| Page | DOM | Requêtes | Transféré | Indice du kit |
|---|---|---|---|---|
| Accueil, avant | 1 584 | 19 | 22 083 Ko | 37,4 (E) |
| Accueil, après | 62 | 13 | 146 Ko | 93,5 (A) |
| Tarifs, avant | 2 377 | 9 | 2 455 Ko | 36,8 (E) |
| Tarifs, après | 304 | 3 | 24 Ko | 91,3 (A) |
| Tableau de bord, avant | 1 562 | 10 | 3 016 Ko | 45,1 (D) |
| Tableau de bord, après | 44 | 4 | 24 Ko | 97,5 (A) |

**Où était le poids.** Sur l'accueil d'origine, les 11 images PNG pèsent 21 114 Ko sur 22 083 (96 %). Viennent ensuite les
quatre polices (481 Ko), la bibliothèque `vendor.js` (358 Ko), le traceur tiers (90 Ko, poids supposé par l'outil) et le HTML
(39 Ko, à cause d'un menu écrit trois fois). Le tableau de bord interroge `/api/stats` toutes les 2 secondes : 1 800 requêtes
par heure et par onglet ouvert.

**Sur une connexion bridée.** Lighthouse 12.8.2, téléphone simulé, réseau 4G lent simulé (1,6 Mbit/s, latence 150 ms),
processeur ralenti 4 fois, une seule exécution par page.

| Page | Plus grand élément affiché, avant | après | Score de performance, avant | après | Accessibilité, avant | après |
|---|---|---|---|---|---|---|
| Accueil | 74,8 s | 1,5 s | 70 | 99 | 92 | 100 |
| Tarifs | 12,5 s | 1,1 s | 62 | 99 | 93 | 100 |
| Tableau de bord | 15,3 s | 1,1 s | 62 | 100 | 92 | 100 |

**Limites des outils.**
- L'indice du kit est un indice simplifié inspiré d'EcoIndex, pas l'EcoIndex officiel. Nous avons donc aussi calculé
  l'EcoIndex avec la formule officielle (le fichier `ecoIndex.js` de l'extension GreenIT-Analysis), sur des mesures prises dans
  Microsoft Edge le 14 décembre 2026 : accueil 36,7 (E) → 91,4 (A) ; tarifs 39,3 (E) → 84,5 (A) ; tableau de bord 41,6 (D) →
  94,7 (A). L'écart le plus fort avec l'indice du kit est sur les tarifs (84,5 contre 91,3) : la formule officielle classe
  les 304 éléments du comparatif par rapport à un échantillon de pages réelles, alors que le kit les rapporte à un plafond
  de 2 000. Nous n'avons pas utilisé l'interface de l'extension elle-même, seulement son code de calcul.
- L'indice ne voit ni le travail du processeur, ni le rafraîchissement automatique, ni un parcours complet. Nous suivons donc
  en plus le nombre de requêtes par heure d'onglet ouvert (1 800 avant, 60 au plus après) et le poids du JavaScript.
- Lighthouse simule le réseau et le téléphone. Ce n'est pas un essai sur un téléphone ancien réel, et une seule exécution ne
  donne pas la dispersion. Le temps de blocage du processeur n'a pas baissé (0 ms avant, 0 à 144 ms après) : la bibliothèque
  d'origine du laboratoire ne fait presque aucun calcul, le gain vient du réseau.
- Le poids du traceur (90 Ko) est une valeur supposée par l'outil, le script n'étant pas téléchargé.

## Pages

Le service rendu a été listé avant toute modification : sections `offre` et `temoignages` avec les six portraits, tableau des
trois offres et leurs prix, les trois indicateurs chargés depuis `/api/stats`, un texte alternatif sur chaque image. Rien de
cela n'a été retiré, et le carrousel, la bannière et le comparatif sont conservés.

| Étape | Changement | Effet mesuré (accueil sauf mention) |
|---|---|---|
| Images | 11 PNG convertis en WebP, à la taille d'affichage (portraits à 2 fois : 192 px pour 96 px affichés) | 21 114 Ko → 143 Ko |
| Chargement différé | `loading="lazy"` sur toutes les images sauf la première ; version 640 px de l'en-tête pour les petits écrans | Les images hors écran ne sont demandées qu'à l'approche du défilement. Non mesuré : l'outil du kit télécharge tout |
| JavaScript | `vendor.js` supprimé. Le carrousel défile en CSS (`scroll-snap`), au doigt ou au clavier | 358 Ko → 0 ; tableau de bord : 359 Ko → 1 Ko |
| Polices | Quatre fichiers WOFF2 remplacés par la police du système | 481 Ko et 4 requêtes en moins par page |
| Tiers | Traceur supprimé (plus de bandeau de consentement à prévoir pour lui) | 1 requête vers un autre domaine en moins |
| DOM | Un seul menu de 4 liens au lieu de trois menus de 120 liens ; détail des fonctions sur `fonctions.html` ; un seul comparatif lisible sur tous les écrans | 1 584 → 62 éléments ; tarifs : 2 377 → 304 |
| Rafraîchissement | 60 s au lieu de 2 s, onglet visible seulement, bouton « Actualiser », message si le réseau manque | 1 800 → 60 requêtes par heure au plus |

**Accessibilité.** Lien d'évitement, un seul titre de niveau 1, tableaux avec en-têtes de lignes et de colonnes, zones
défilantes atteignables au clavier, indication visible du focus, état du tableau de bord annoncé (`role="status"`). Lighthouse
passe de 92-93 à 100 ; l'écart d'origine était la taille des cibles tactiles du menu. Ce score est un contrôle automatique : il
ne remplace pas un audit RGAA, qui n'a pas été fait. Un parcours au clavier piloté par script (touche Tab) atteint tous les
éléments interactifs des cinq pages, avec un focus visible sur chacun ; « Actualiser » répond à la touche Entrée et le
carrousel défile aux flèches.

**Compatibilité.** Accueil, fonctions et tarifs n'ont aucun script. Le tableau de bord a besoin de JavaScript (`fetch`) pour
ses trois indicateurs : c'est notre principal point faible, noté comme critère non satisfait. Nous n'avons testé sur aucun
téléphone réel.

## Serveur

Configuration dans `nginx/default.conf`, vérifiée avec `curl -I` :

| Ressource | Avant | Après |
|---|---|---|
| Pages HTML | ni compression ni cache ; accueil 38,3 Ko | gzip, `Cache-Control: no-cache` ; accueil 3,4 Ko → 1,1 Ko compressé |
| CSS, JavaScript | ni compression ni cache | gzip (CSS 3,2 → 1,2 Ko ; JS 1,5 → 0,7 Ko), `public, max-age=2592000` (30 jours) |
| Images WebP | — | cache 30 jours, pas de gzip (déjà compressées : 37 006 octets avec ou sans) |
| `/api/stats` | aucun en-tête de cache | `private, no-cache` |

**Revalidation.** Une page déjà vue est redemandée avec son `ETag` : nginx répond `304` et 0 octet de contenu (mesuré sur
`/index.html` et sur `/api/stats`). Un client qui ouvre le tableau de bord chaque jour ne retélécharge donc ni la feuille de
style, ni le script, ni le graphique.

**Choix assumés.** Pas de `immutable` : nos fichiers n'ont pas d'empreinte dans leur nom, une correction doit pouvoir arriver
au plus tard à 30 jours. Les indicateurs sont en `private` car ils appartiennent à un client. En production, il resterait à
activer HTTPS et HTTP/2, à ajouter l'empreinte dans les noms de fichiers et à envisager Brotli.

**Données.** Le laboratoire n'a pas de base de données. Nous proposons une politique, non mise en œuvre : journaux d'accès
détaillés 90 jours puis agrégats anonymes ; sauvegardes 7 quotidiennes, 4 hebdomadaires et 12 mensuelles (23 copies au lieu de
365) ; comptes inactifs archivés après 2 ans puis supprimés après information du client ; factures conservées 10 ans
(obligation comptable), en stockage froid après l'exercice.

## Empreinte

Calculs dans `analyse/empreinte.yaml`, avec les hypothèses du cadre (6 serveurs, 350 W, PUE 1,4, 0,052 kgCO2e/kWh,
1 300 kgCO2e par serveur, 4 ans).

- Énergie : 6 × 0,350 kW × 8 760 h × 1,4 = 25 754 kWh par an.
- Usage : 25 754 × 0,052 = 1 339 kgCO2e par an.
- Fabrication : 6 × 1 300 / 4 = 1 950 kgCO2e par an.
- Total : 3 289 kgCO2e par an, dont 59 % pour la fabrication.
- Intensité par visite, part des serveurs seulement : 3 289 kg / 15,36 millions de visites par an ≈ 0,21 gCO2e.

**Transfert.** Avant : (300 000 × 22 083 + 80 000 × 2 455 + 900 000 × 3 016) Ko = 9 536 Go par mois. Après, avec nos pages
mesurées : (300 000 × 145,9 + 80 000 × 23,7 + 900 000 × 24,2) Ko = 67 Go par mois, soit 99,3 % de moins. C'est un majorant
(premières visites). Si 80 % des visites du tableau de bord sont des retours qui ne transfèrent qu'environ 1 Ko grâce au cache
(hypothèse), cette page passerait de 21,8 à environ 5 Go par mois.

**Ce que nos optimisations ne changent pas.** Le calcul des serveurs dépend seulement des hypothèses du cadre : alléger les
pages ne modifie pas ces 3 289 kgCO2e. Le gain réel est ailleurs, et nous ne savons pas le chiffrer en CO2 : moins de données
sur le réseau mobile, moins de travail pour les téléphones anciens, et peut-être moins de serveurs à terme (à mesurer).

**Sensibilité.**

| Hypothèse modifiée | Total (kgCO2e/an) | Part de la fabrication |
|---|---|---|
| Cadre | 3 289 | 59 % |
| PUE 1,2 / 1,6 | 3 098 / 3 481 | 63 % / 56 % |
| Fabrication d'un serveur −30 % / +30 % | 2 704 / 3 874 | 50 % / 65 % |
| Électricité à 0,2 / 0,4 kgCO2e/kWh | 7 101 / 12 252 | 27 % / 16 % |

La fabrication reste le premier poste tant que l'électricité est peu carbonée. Avec une électricité à 0,2 kgCO2e/kWh ou plus,
l'usage domine : la conclusion dépend donc du pays d'hébergement. Toutes ces valeurs sont des ordres de grandeur.

## Fabrication

Allonger la durée de vie des serveurs de 4 à 6 ans ramène la fabrication annuelle de 1 950 à 1 300 kgCO2e, et le total de
3 289 à 2 639 kgCO2e par an : 19,8 % de moins, sans toucher au code. C'est l'action la plus efficace du périmètre estimé,
mais elle dépend de l'hébergeur et de la direction, pas de l'équipe de développement.

Propositions :
- demander à l'hébergeur ses indicateurs (PUE, eau, intensité de l'électricité) et un engagement sur 6 ans ;
- vérifier le dimensionnement : 6 serveurs à 350 W en moyenne pour des pages désormais statiques et légères, c'est à mesurer ;
- pour le parc interne, garder les postes plus longtemps et acheter du reconditionné.

Le levier le plus important est hors de notre calcul : les terminaux des clients. Des pages de 24 à 146 Ko, sans script hors du
tableau de bord, restent utilisables sur un téléphone ancien et ne poussent pas à le remplacer. Nous ne l'avons pas
chiffré.

## Démarche

**RGESN.** Auto-évaluation sur 16 critères résumés du référentiel : 8 satisfaits, 7 non satisfaits, 1 non applicable. Le
détail et le plan d'action sont publiés sur le site, page `ecoconception.html`. Non satisfaits : référent, terminaux cibles,
HTTPS et HTTP/2, tableau de bord sans JavaScript, politique de données, indicateurs de l'hébergeur, durée de vie des serveurs.

**Budget en intégration continue.** `outils/budget.py` échoue (code de sortie 1) si une page dépasse 500 Ko, 20 requêtes,
800 éléments, 100 Ko de JavaScript, ou charge un tiers. Il passe sur nos cinq pages et échoue sur les trois pages d'origine.
L'étape est décrite dans `.github/workflows/sobriete.yml` : elle sert le site avec le nginx du dépôt, puis mesure. Elle tourne sur GitHub Actions
(dépôt `MTDev1998/grl-801-orvane`) : la première exécution, le 12 décembre 2026, a réussi, budget et vérificateur compris.

**Effet rebond.** Un tableau de bord plus rapide sera ouvert plus souvent. Nous suivons donc le transfert mensuel total et le
nombre de requêtes vers `/api/stats`, pas seulement le poids par page. La marge sous le budget (146 Ko pour 500) n'est pas à
dépenser : toute fonction qui l'entame doit être justifiée.

**Communication proposée, sans allégation générique.**
- « La page d'accueil d'Orvane est passée de 22 Mo à 146 Ko (première visite, mesure du 11 décembre 2026). »
- « Sur un réseau 4G lent simulé, elle s'affiche en 1,5 seconde au lieu de 75. »
- « Notre déclaration d'écoconception détaille ce qui est fait et les 7 critères qui restent à traiter. »

Au lieu de « logiciel neutre en carbone », que nous ne pouvons pas démontrer : « Nous avons réduit de 99 % les données
transférées par nos pages. Nous ne compensons pas nos émissions et ne nous disons pas neutres en carbone. »

**Prochaines étapes.** Tester sur des téléphones réels ; afficher les indicateurs sans
script ; HTTPS et empreinte dans les noms de fichiers ; discussion avec l'hébergeur sur la durée de vie.

**Usage d'une IA générative.** Nous avons utilisé un assistant d'IA générative (Claude) pour écrire les pages, les scripts et
cette note. Toutes les mesures citées ont été exécutées sur notre poste ; aucun chiffre d'impact ne vient de l'assistant.
