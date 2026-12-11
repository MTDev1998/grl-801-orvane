# Exigences — projet GRL-801

| Code | Exigence |
|---|---|
| F1 | Le service rendu est conservé (éléments du cadre, prix, indicateurs chargés depuis /api/stats). |
| F2 | Aucune ressource introuvable. |
| F3 | Toute image a un texte alternatif. |
| P1 | Chaque page : 500 Ko transférés au plus, 20 requêtes au plus, 800 éléments DOM au plus, indice B au moins. |
| S1 | CSS, JavaScript et JSON servis compressés. |
| S2 | Ressources statiques en cache 30 jours au moins ; pages HTML 1 heure au plus (ou revalidées). |
| S3 | Images en WebP ou AVIF, 2 fois leur taille d'affichage au plus. |
| S4 | Chargement différé (`loading="lazy"`) de toutes les images sauf la première de la page. |
| R1 | Aucune ressource tierce (traceurs, polices ou bibliothèques hébergées ailleurs). |
| R2 | Pas de rafraîchissement automatique plus fréquent qu'une fois par minute. |
| E1 | Empreinte annuelle des serveurs (2 % près). |
| E2 | Effet de l'allongement de la durée de vie à 6 ans. |
| E3 | Transfert mensuel avant (3 %) et après (10 %, sur vos pages). |
| N1 | `analyse/note.md` : sections Mesures, Pages, Serveur, Empreinte, Fabrication, Démarche. |
