# OneRef · Questions probables du professeur et réponses

26 questions. Chaque réponse tient en 30 secondes. La question est donnée aussi en anglais. **(P)** = Peter répond, **(C)** = Charles répond.

## Problème et protocole

**1. Quelle est la question de recherche, en une phrase ?** *(What is the research question?)* **(P)**
Quelle part du gain multi-agents annoncé par SiGMA (85,2 %) survit sous un protocole strict : une seule référence, aucun texte ajouté, aucun entraînement, aucun réglage sur le test ?

**2. Pourquoi une seule image de référence ?** *(Why only one reference?)* **(P)**
Pour mesurer ce qui reste quand on retire les avantages d'information. Nous prenons uniquement `random_templates[0]` : le système ne choisit pas sa référence. SiGMA utilise jusqu'à 256 images normales.

**3. Votre résultat est-il comparable au leaderboard MMAD ?** *(Is it comparable with the leaderboard?)* **(P)**
Pas directement. Les protocoles diffèrent : entraînement sur MMAD, plusieurs références ou texte ajouté selon les méthodes. Nous comparons surtout nos propres systèmes entre eux, sur les mêmes images et les mêmes questions.

**4. Pourquoi 200 images de test seulement ?** *(Why only 200 test images?)* **(P)**
Le temps : environ 45 h de GPU portable pour 2 000 images. La taille a été fixée par écrit avant toute réponse sur le test. Les 200 images sont un sous-ensemble des 2 000 prévues.

**5. Avec 200 images, pouvez-vous conclure que l'équipe n'apporte rien ?** *(Can you conclude the team adds nothing?)* **(P)**
Non. La puissance estimée pour détecter le gain de 0,6 point vu sur dev n'est que d'environ 6 % à 200 images, et 40 % à 2 000. Nous disons « aucun gain démontré », pas « gain nul prouvé ».

**6. Comment évitez-vous le surapprentissage sur le test ?** *(How do you avoid test leakage?)* **(P)**
Découpage dev/test stratifié avec graine fixe. Tous les choix sont faits sur dev, la configuration est gelée le 19 novembre, le test est lancé une fois, et la ligne de commande refuse le split test sans configuration gelée. Réserve : après ces 200 images, rien ne doit être réglé avant le run sur 2 000.

**7. Le juge a été conçu après avoir regardé le dev. N'est-ce pas biaisé ?** *(Was the judge designed on dev?)* **(P)**
Si, et c'est pourquoi son gain sur dev (+1,9, p = 0,009) est optimiste. Sur le test il vaut +1,4 avec p = 0,47 : il n'est pas confirmé.

## Systèmes de référence et statistiques

**8. Que sont B0 à B4 ?** *(What are the baselines?)* **(C)**
B0 : choix au hasard (28,6 % attendu sur dev). B1 : Qwen seul. B2 : InternVL seul. B3 : Qwen interrogé 3 fois avec vote, pour égaler le budget de calcul. B4 : vote des deux lecteurs, sans vérificateur ni juge. Précision importante : sur dev, B1 à B3 reçoivent l'indice de l'expert ; « Qwen seul » sans indice est une ligne séparée.

**9. Pourquoi B3 est-il indispensable ?** *(Why the equal-compute vote?)* **(C)**
Le système fait 2,64 appels de modèle par question. Sans B3, un gain pourrait venir seulement du calcul supplémentaire. Sur dev, B3 obtient 65,6 contre 65,9 pour un seul appel : répéter le même modèle n'aide pas. B3 n'a pas été lancé sur le test.

**10. Pourquoi le test de McNemar ?** *(Why McNemar?)* **(P)**
Les deux systèmes répondent aux mêmes questions. McNemar ne regarde que les questions où ils divergent : par exemple 44 contre 44 sur le test entre S et Qwen avec expert, donc p = 1. Limite : les questions d'une même image ne sont pas indépendantes ; les intervalles bootstrap, eux, rééchantillonnent par image.

**11. Pourquoi la moyenne des 7 sous-tâches et la précision équilibrée ?** *(Why this metric?)* **(C)**
Pour que les sous-tâches nombreuses ne dominent pas, et pour qu'un modèle répondant toujours « pas de défaut » ne paraisse pas bon en discrimination. Notre métrique concorde avec le script officiel à moins de 0,2 point sur dev.

## Le système

**12. Est-ce vraiment un système multi-agents ? L'orchestrateur n'est pas un LLM.** *(Is it really multi-agent?)* **(C)**
C'est un workflow orchestré : cinq rôles avec des entrées et sorties typées, dans un ordre fixe écrit en Python. Ce choix donne des runs reproductibles et reprenables. Il n'y a ni dialogue libre ni planification par les agents ; nous le disons clairement.

**13. Que fait exactement l'expert visuel ?** *(What does the visual expert do?)* **(C)**
Avec DINOv3 gelé, il calcule pour chaque patch de la pièce la distance au patch le plus proche de la référence. Il en tire une carte d'anomalie, un score, la région la plus différente sur une grille 3×3 et un zoom, transmis aux lecteurs.

**14. D'où vient le gain principal ?** *(Where does the gain come from?)* **(P)**
De l'expert : sur le test, Qwen passe de 64,5 à 70,3 % (p < 0,001). La localisation passe de 32,5 à 57,0 % et les défauts manqués de 81,7 à 16,7 %. Le prix est élevé : les fausses alarmes montent de 1,3 à 53,2 %.

**15. Le vérificateur réduit-il les fausses alarmes, comme prévu ?** *(Does the verifier reduce false alarms?)* **(C)**
Non, notre hypothèse est rejetée. Sur dev, sans juge, les fausses alarmes passent de 45,2 à 55,1 % avec le vérificateur, tandis que les défauts manqués baissent de 27,6 à 18,8 %. En moyenne il n'apporte que +0,2 point : 281 réponses corrigées, 173 cassées.

**16. Pourquoi des modèles différents pour les deux lecteurs ?** *(Why heterogeneous readers?)* **(C)**
Pour que leurs erreurs diffèrent : sur 76 % des questions du dev, au moins un des deux a juste. Mais InternVL 4B est 5,7 points sous Qwen, donc le simple vote perd plus qu'il ne gagne. L'ablation avec deux lecteurs identiques n'a pas été faite proprement sur tout le dev.

**17. Que se passe-t-il quand un modèle répond mal au format ?** *(What about invalid outputs?)* **(C)**
La réponse est validée avec Pydantic, relancée une fois, puis comptée comme une erreur : elle reste au dénominateur. En 8B, sur les 50 images de la sonde : 0 réponse invalide sur 241 pour le lecteur A et 2 pour le lecteur B.

## Résultats et limites

**18. Où le système échoue-t-il le plus ?** *(Where does it fail?)* **(C)**
Sur MVTec LOCO (59,4 % au test) et GoodsAD (63,0 %). LOCO contient des défauts logiques, comme une pièce manquante ; dans GoodsAD la référence est souvent un autre produit. Sur dev, les deux tiers des erreurs n'ont jamais été résolues par aucun agent.

**19. 48 % de fausses alarmes : est-ce utilisable en usine ?** *(Is this usable in production?)* **(P)**
Non. Presque une pièce saine sur deux est rejetée. C'est un résultat de recherche ; il faudrait calibrer le seuil selon le coût d'une fausse alarme et celui d'un défaut manqué, et aligner les images.

**20. Avez-vous fait l'analyse d'erreurs prévue ?** *(Did you do the error analysis?)* **(P)**
En partie. Les 1 316 erreurs du dev sont tracées automatiquement : 66 % jamais résolues, 26 % perdues au juge, 8 % à la réouverture. La grille de 100 cas à étiqueter à la main (perception, raisonnement, orchestration, annotation) est prête mais non remplie.

**21. Votre résultat négatif est-il intéressant ?** *(Why does a negative result matter?)* **(P)**
Oui : il dit quel composant compte (les éléments visuels de l'expert), combien (+5,8 points au test), et lesquels n'apportent pas de gain démontré (vérificateur, et juge sur le test). C'était prévu dans le plan comme résultat valable.

## La version 8B

**22. Que montrent les résultats 8B ?** *(What do the 8B results show?)* **(C)**
Sur 100 images de dev : 64,5 % pour le pipeline (IC 95 % : 59,7 – 69,5), 65,5 % pour le lecteur A et 59,4 % pour le lecteur B. Aucun gain démontré par rapport au meilleur lecteur. Les lecteurs reçoivent l'indice de l'expert et sont notés après réouverture.

**23. Pourquoi la 8B ne fait-elle pas mieux que la 4B ?** *(Why is 8B not better than 4B?)* **(C)**
On ne peut pas conclure : 100 images contre 835, pas le même ensemble, des poids et un serveur différents (FP8 avec vLLM contre 4 bits avec Ollama). Il faudrait comparer les deux sur les mêmes images.

**24. Qwen3-VL-8B est rapporté à 73,9 %. Pourquoi êtes-vous bien plus bas ?** *(Why far below the reported 73.9 %?)* **(C)**
Nous ne savons pas encore. 73,9 % dépasse la borne haute de notre intervalle (69,5), donc l'échantillon seul l'explique probablement mal. Pistes non testées : prompt et format de sortie différents, notre indice et notre zoom, la quantification FP8, des images différentes. Le run « Qwen seul » sans indice aide à isoler l'effet de l'indice.

**25. Qu'est-ce qui a été difficile avec la 8B ?** *(What was hard with 8B?)* **(C)**
La mémoire d'une L4 de 24 Go : en précision 16 bits les lecteurs ne tenaient pas avec un contexte suffisant, d'où le FP8 ; le juge a échoué une fois au démarrage faute de mémoire, d'où un nouvel essai automatique. Un run complet prend plusieurs heures, d'où la sauvegarde par paliers de 50 images.

**26. Si vous aviez deux semaines de plus ?** *(What would you do next?)* **(P)**
Le test sur 2 000 images avec la configuration gelée, B3 sur le test, l'étiquetage des 100 erreurs, puis, sur dev uniquement : alignement des images, réponses routées par sous-tâche (66,9 % en validation croisée contre 66,5 %, exploratoire) et un juge calibré.

## Si on vous demande un chiffre que vous n'avez pas
Dites-le : « Nous ne l'avons pas mesuré. » Puis indiquez comment vous le mesureriez.
