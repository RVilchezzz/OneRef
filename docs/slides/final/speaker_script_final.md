# OneRef · Final presentation · Speaker script (EN · ES · FR)

Deck: `OneRef – Final Results (IA025) – 8B.pptx` (19 slides). Speakers: **Peter** (1–3, 9–11, 16–18) · **Charles** (4–8, 12–15) · both (19).
Length: about 11–14 min of speech (1,612–1,782 words per language); Charles speaks about 54% of it. If you run over, shorten slides 4, 7, 8, 13 and 17.

- [English](#english) · [Español](#español) · [Français](#français)

Slides 14–15 are the 8B part (Charles). If a later tier (100, 200, …) is saved before the talk, update the 8B figures: deck slides 3, 6, 15 and 17; script slides 15 and 18 and the 8B questions.

---

## English

### 1 · Cover — Peter
Good morning. We are Peter Roque Vilchez and Charles Maxime Doudy, and this is OneRef, a training-free multi-agent system for industrial inspection. Our question: does a team of small open models inspect better than a single model, when it has only one reference photo? On the right, a real part from MMAD and the anomaly map of our visual expert.

### 2 · Context — Peter
The task is simple to state. We get one photo of a normal part, one photo of the part to inspect, and multiple-choice questions: is there a defect, where, of what type? No training, no added text, one reference per image. We evaluate on MMAD: 8,366 images, 39,670 questions, seven subtasks and four sources. SiGMA reports 85.2 % with a team of agents, but uses up to 256 normal images. How much of that gain survives with only one? Our success test was fixed in the plan: the team must beat the best single reader and an equal-compute vote, with a McNemar p below 0.05.

### 3 · Plan vs. reality — Peter
Several things changed. We planned 8B readers on Colab; our main results use 4B readers on one laptop with a 6 GB GPU. We added a conflict judge, because with two voters every disagreement is a tie. The test was run on 200 images, on November 25, instead of about 2,000. The last change matters most: what we first called the single model already received the expert's hint. So we split it in two: Qwen alone, and Qwen plus expert. The system was frozen on November 19. Charles will show you the system.

### 4 · The system — Charles
Thank you, Peter. There are five steps in a fixed order. First, a visual expert based on DINOv3 produces an anomaly map, a region and a crop. Second, two readers, Qwen3-VL and InternVL3.5, answer the question. Third, a verifier made of rules and a Gemma model can reopen a conflict, once at most. Fourth, a judge steps in only when the readers disagree. Fifth, a vote in plain Python gives the final answer. Only one model is on the GPU at a time: each agent runs over the whole split and saves every image to disk, so a crash resumes where it stopped. Agents exchange validated JSON. The cost is 2.64 model calls per question, against one for a single reader.

### 5 · One real part — Charles
Here is a real test part: a bottle with contamination, and the question "where is the defect?". Without the expert, Qwen first says there is no defect, then places it on the lip. With the expert's map and crop, Qwen finds the center of the opening, which is correct. InternVL answers the outer surface, which is wrong. The readers disagree, so the judge decides, and it picks the correct answer. This is the best case for the system.

### 6 · What worked, what went wrong — Charles
What worked: the full pipeline ran on all 835 dev images, our metric matches the official MMAD script within 0.2 points, and every ablation can be recomputed from cached answers without a GPU. What went wrong: InternVL first returned the JSON schema instead of answers, Gemma returned empty answers with thinking turned on, and a server error stopped an overnight run. Most of our time went into making small models follow a contract.
I also got the 8B version running on my own Colab session; I will come back to it after the error analysis.

### 7 · The expert — Charles
The expert alone, separating normal from defective parts on 835 dev images, reaches an AUROC of 0.84 on DS-MVTec, 0.78 on VisA, 0.62 on MVTec LOCO and 0.51 on GoodsAD, which is chance. On the left, the hot spot is exactly on the defect. On the right, the reference is a different box, so the whole image lights up. That is why we switch off the expert's vote on GoodsAD.

### 8 · When the reference is wrong — Charles
This is the opposite of slide 5. The part is normal, but the only reference is a different bottle. The expert says the difference is high. Qwen alone correctly answers "no defect". With the hint, both readers call the part defective. On unaligned images the expert's score saturates, so its hint says "high" for almost every part. Peter will now present the results.

### 9 · Results on dev — Peter
Thank you, Charles. On the 835 dev images, 3,937 questions, our full system S comes first with a mean of 66.5 %. But the lead is only 0.6 points over Qwen with the expert, and 0.9 over the equal-compute vote. With p equal to 0.28 against Qwen with the expert, this is within noise. On dev, the success test is not met.

### 10 · Three steps on the test — Peter
This is our key slide, on the same 200 test images for all three systems. Qwen alone scores 64.5 %. Adding the expert's evidence gives 70.3 %, a gain of 5.8 points with p below 0.001. Adding the whole team on top gives 70.1 %: no gain at all. The dev set had shown the same shape on 82 images.

### 11 · Test, frozen system — Peter
Looking closer: the expert wins 158 questions and loses 85. The team wins exactly 44 and loses 44, so p equals 1. Compared with Qwen plus expert, the full system raises slightly fewer false alarms, 48 % against 53 %, with about the same missed defects. Without the expert, Qwen answers "no defect" to 82 % of defective parts. The judge adds 1.4 points on the test, which is not significant. Charles will break this down by agent.

### 12 · What each agent adds — Charles
On dev, the expert's hint brings about 7 points on 82 images, with p at 0.12, and raises localization accuracy from 39.5 to 68.4 %, but with more false alarms. The judge adds 1.9 points, significantly. The verifier adds only 0.2: it turns 281 answers right and 173 wrong, and the effect almost disappears in the vote. Asking the same model three times does not help. There is still room: for 76 % of questions, at least one of the two readers is right.

### 13 · Where the system fails — Charles
We traced the 1,316 wrong answers on dev. In 871 of them, two thirds, no reader ever proposed the right option: no team organisation can recover those. The weakest sources are MVTec LOCO, at 58.5 %, and GoodsAD, at 62.9 %: unaligned references and logical defects such as missing parts. Before the discussion, here is the 8B version that I ran.

### 14 · The 8B version — Charles
Our main results use 4B models. In parallel, I ran the same five agents with 8B models on my own Colab session, on an L4 GPU with 24 GB. The readers are Qwen3-VL-8B and InternVL3.5-8B, and Gemma 4 E4B acts as verifier and judge. The expert is still DINOv3, with the same calibration, and the protocol is unchanged: one reference, dev images only. Memory was the main difficulty. In 16-bit precision the readers did not leave enough room, so I use FP8 weights. The judge also failed once by running out of GPU memory at start-up, so I added an automatic retry. Because a full run takes many hours, it now proceeds in tiers of 50 images: after each tier, every voter's answer and the scores are saved to Drive, and an interrupted run resumes where it stopped.

### 15 · First 8B result — Charles
Here are the first two tiers, 100 dev images. The full pipeline scores 64.5 %, with a 95 % interval from 59.7 to 69.5. Reader A, Qwen, scores 65.5 %, and reader B 59.4 %. So the team is one point below its best reader, which is far inside the uncertainty: no gain and no loss can be concluded. Note that both readers receive the expert's hint. The judge was right on 41 of 89 answers, on questions where the readers disagreed. By subtask, the system is strongest on object classification, 84.8 %, and defect analysis, 75.0 %, and weakest on defect classification, 43.3 %, and localization, 55.2 %. For localization, one hypothesis to test is the verifier rule that pushes readers towards the expert's region, even when that region is wrong. These figures cannot be compared with the 4B ones, because the images differ. Peter will now discuss the results as a whole.

### 16 · Discussion — Peter
We expected a team of different small models to beat a single reader, as SiGMA suggests. We got a small, non-significant lead on dev and a tie on the test against a reader that receives the same evidence. Against a reader without evidence, the system clearly wins: 70.1 against 64.5. This agrees with work showing that debate often fails to beat simple baselines. Our limits: 4-bit 4B models, a 200-image test with about 3 points of uncertainty, only 82 dev images for Qwen alone, a judge designed after looking at dev, and very low power to detect a gain of 0.6 points.

### 17 · Plan vs. delivery — Peter
Here is our balance against the objectives of the plan. Done: the whole system, the strict protocol, the frozen test, the ablations of the expert, verifier and judge, and the statistics. On the reference systems: random choice gives 28.6 % on dev, and both single readers were measured on dev and test. The equal-compute vote and the two-reader vote were run on dev, 65.6 and 64.4 %, but not on the test. Partial or not done: the test has 200 images instead of about 2,000, the other ablations were not run, the failures were traced automatically but not labelled by hand, and 8B covers only part of dev. Our success test is not met.

### 18 · Conclusion — Peter
Our answer: under a strict protocol, the team does not beat one reader that has the same evidence. In our data, evidence helps more than debate: the visual expert brings 5.8 points on the test. Next steps are the 2,000-image test, image alignment for GoodsAD, a calibrated judge, a stronger second reader, and finishing the 8B evaluation, where our first 100 images give 64.5 %. It is a negative result, but a measured one.

### 19 · Thank you — Both
**Peter:** The code, the configurations and the result files are on GitHub.
**Charles:** Thank you. We are happy to take your questions.

### Likely questions on the 8B run
- **Why is 8B (64.5 %) below 4B (66.5 %)?** They cannot be compared: 100 images against 835, and not the same set. The 8B interval, 59.7 to 69.5, contains the 4B figure.
- **What changes in the 8B setup?** Larger readers, Gemma 4 E4B as verifier and judge, and FP8 weights on a Colab L4 GPU so that the models fit. Same one-reference protocol and DINOv3 expert.
- **Is the 8B judge useful?** It was right on 41 of 89 answers. We have no run without it on these images, so we cannot say.

---

## Español

### 1 · Portada — Peter
Buenos días. Somos Peter Roque Vilchez y Charles Maxime Doudy, y presentamos OneRef, un sistema multiagente sin entrenamiento para inspección industrial. Nuestra pregunta: ¿un equipo de modelos abiertos pequeños inspecciona mejor que un solo modelo cuando solo tiene una foto de referencia? A la derecha, una pieza real de MMAD y el mapa de anomalías de nuestro experto visual.

### 2 · Contexto — Peter
La tarea es fácil de plantear. Recibimos una foto de una pieza normal, una foto de la pieza a inspeccionar y preguntas de opción múltiple: ¿hay un defecto?, ¿dónde?, ¿de qué tipo? Sin entrenamiento, sin texto añadido y con una sola referencia por imagen. Evaluamos en MMAD: 8.366 imágenes, 39.670 preguntas, siete subtareas y cuatro fuentes. SiGMA reporta un 85,2 % con un equipo de agentes, pero usa hasta 256 imágenes normales. ¿Cuánto de esa ganancia sobrevive con una sola? El criterio de éxito se fijó en el plan: el equipo debe superar al mejor lector individual y a un voto de igual costo computacional, con un p de McNemar menor que 0,05.

### 3 · Plan frente a realidad — Peter
Cambiaron varias cosas. Habíamos previsto lectores 8B en Colab; nuestros resultados principales usan lectores 4B en un portátil con una GPU de 6 GB. Añadimos un juez de conflictos, porque con dos votantes todo desacuerdo es un empate. El test se ejecutó con 200 imágenes, el 25 de noviembre, en lugar de unas 2.000. El último cambio es el más importante: lo que llamábamos modelo único ya recibía la pista del experto. Por eso lo separamos en dos: Qwen solo y Qwen con experto. El sistema se congeló el 19 de noviembre. Charles va a mostrar el sistema.

### 4 · El sistema — Charles
Gracias, Peter. Son cinco pasos en un orden fijo. Primero, un experto visual basado en DINOv3 produce un mapa de anomalías, una región y un recorte. Segundo, dos lectores, Qwen3-VL e InternVL3.5, responden la pregunta. Tercero, un verificador formado por reglas y un modelo Gemma puede reabrir un conflicto, como máximo una vez. Cuarto, un juez interviene solo cuando los lectores no coinciden. Quinto, un voto escrito en Python da la respuesta final. Solo hay un modelo en la GPU a la vez: cada agente recorre todo el conjunto y guarda cada imagen en disco, así que tras un fallo se continúa donde se quedó. Los agentes intercambian JSON validado. El costo es de 2,64 llamadas por pregunta, frente a una de un lector solo.

### 5 · Una pieza real — Charles
Esta es una pieza real del test: una botella contaminada, con la pregunta «¿dónde está el defecto?». Sin el experto, Qwen dice primero que no hay defecto y luego lo sitúa en el borde. Con el mapa y el recorte del experto, Qwen encuentra el centro de la abertura, que es correcto. InternVL responde la superficie exterior, que es incorrecto. Como los lectores discrepan, decide el juez, y elige la respuesta correcta. Es el mejor caso para el sistema.

### 6 · Lo que funcionó y lo que falló — Charles
Funcionó: el pipeline completo corrió sobre las 835 imágenes de dev, nuestra métrica coincide con el script oficial de MMAD con menos de 0,2 puntos de diferencia, y cada ablación se puede recalcular sin GPU a partir de las respuestas guardadas. Falló: al principio InternVL devolvía el esquema JSON en lugar de respuestas, Gemma daba respuestas vacías con el modo de razonamiento activado, y un error del servidor detuvo una ejecución nocturna. La mayor parte del tiempo se fue en lograr que modelos pequeños respetaran un formato.
Además, hice funcionar la versión 8B en mi propia sesión de Colab; vuelvo sobre ella después del análisis de errores.

### 7 · El experto — Charles
El experto solo, separando piezas normales y defectuosas en las 835 imágenes de dev, alcanza un AUROC de 0,84 en DS-MVTec, 0,78 en VisA, 0,62 en MVTec LOCO y 0,51 en GoodsAD, es decir, azar. A la izquierda, el punto caliente cae justo sobre el defecto. A la derecha, la referencia es una caja distinta, así que se ilumina toda la imagen. Por eso desactivamos el voto del experto en GoodsAD.

### 8 · Cuando la referencia es incorrecta — Charles
Es el caso opuesto al de la diapositiva 5. La pieza es normal, pero la única referencia es otra botella. El experto indica una diferencia alta. Qwen solo responde correctamente «sin defecto». Con la pista, los dos lectores declaran la pieza defectuosa. En imágenes no alineadas, la puntuación del experto se satura y su pista dice «alta» para casi cualquier pieza. Peter presenta ahora los resultados.

### 9 · Resultados en dev — Peter
Gracias, Charles. Sobre las 835 imágenes de dev, 3.937 preguntas, nuestro sistema completo S queda primero con una media del 66,5 %. Pero la ventaja es de solo 0,6 puntos sobre Qwen con experto y de 0,9 sobre el voto de igual costo. Con p igual a 0,28 frente a Qwen con experto, está dentro del ruido. En dev no se cumple el criterio de éxito.

### 10 · Tres pasos en el test — Peter
Esta es la diapositiva clave, con las mismas 200 imágenes de test para los tres sistemas. Qwen solo obtiene 64,5 %. Al añadir la evidencia del experto sube a 70,3 %, una ganancia de 5,8 puntos con p menor que 0,001. Al añadir además todo el equipo queda en 70,1 %: ninguna ganancia. En dev ya habíamos visto la misma forma con 82 imágenes.

### 11 · Test con el sistema congelado — Peter
En detalle: el experto gana 158 preguntas y pierde 85. El equipo gana exactamente 44 y pierde 44, así que p vale 1. Frente a Qwen con experto, el sistema completo produce algo menos de falsas alarmas, 48 % contra 53 %, con casi los mismos defectos no detectados. Sin el experto, Qwen responde «sin defecto» al 82 % de las piezas defectuosas. El juez aporta 1,4 puntos en el test, sin significación estadística. Charles lo desglosa por agente.

### 12 · Lo que aporta cada agente — Charles
En dev, la pista del experto aporta unos 7 puntos sobre 82 imágenes, con p igual a 0,12, y sube la precisión de localización de 39,5 a 68,4 %, aunque con más falsas alarmas. El juez suma 1,9 puntos de forma significativa. El verificador solo suma 0,2: convierte 281 respuestas en correctas y 173 en incorrectas, y el efecto casi desaparece en el voto. Preguntar tres veces al mismo modelo no ayuda. Todavía hay margen: en el 76 % de las preguntas, al menos uno de los dos lectores acierta.

### 13 · Dónde falla el sistema — Charles
Rastreamos las 1.316 respuestas erróneas de dev. En 871, dos tercios, ningún lector propuso nunca la opción correcta: ninguna organización del equipo puede recuperarlas. Las fuentes más débiles son MVTec LOCO, con 58,5 %, y GoodsAD, con 62,9 %: referencias no alineadas y defectos lógicos, como piezas ausentes. Antes de la discusión, presento la versión 8B que ejecuté.

### 14 · La versión 8B — Charles
Nuestros resultados principales usan modelos 4B. En paralelo, ejecuté los mismos cinco agentes con modelos 8B en mi propia sesión de Colab, en una GPU L4 de 24 GB. Los lectores son Qwen3-VL-8B e InternVL3.5-8B, y Gemma 4 E4B hace de verificador y juez. El experto sigue siendo DINOv3, con la misma calibración, y el protocolo no cambia: una referencia y solo imágenes de dev. La principal dificultad fue la memoria. En precisión de 16 bits los lectores no dejaban espacio suficiente, así que uso pesos FP8. El juez también falló una vez por falta de memoria de la GPU al arrancar, y añadí un reintento automático. Como una ejecución completa tarda muchas horas, ahora avanza por tramos de 50 imágenes: después de cada tramo se guardan en Drive la respuesta de cada votante y las puntuaciones, y una ejecución interrumpida continúa donde se quedó.

### 15 · Primer resultado 8B — Charles
Estos son los dos primeros tramos: 100 imágenes de dev. El pipeline completo obtiene 64,5 %, con un intervalo del 95 % entre 59,7 y 69,5. El lector A, Qwen, obtiene 65,5 %, y el lector B 59,4 %. El equipo queda un punto por debajo de su mejor lector, muy dentro de la incertidumbre: no se puede concluir ni ganancia ni pérdida. Hay que tener en cuenta que los dos lectores reciben la pista del experto. El juez acertó 41 de 89 respuestas, en preguntas donde los lectores discrepaban. Por subtarea, el sistema es más fuerte en clasificación de objetos, 84,8 %, y análisis de defectos, 75,0 %, y más débil en clasificación de defectos, 43,3 %, y localización, 55,2 %. En localización, una hipótesis por comprobar es la regla del verificador que empuja a los lectores hacia la región del experto, incluso cuando esa región es errónea. Estas cifras no se pueden comparar con las de 4B, porque las imágenes son distintas. Peter discute ahora los resultados en conjunto.

### 16 · Discusión — Peter
Esperábamos que un equipo de modelos pequeños distintos superara a un solo lector, como sugiere SiGMA. Obtuvimos una ventaja pequeña y no significativa en dev, y un empate en el test frente a un lector que recibe la misma evidencia. Frente a un lector sin evidencia, el sistema gana con claridad: 70,1 contra 64,5. Esto coincide con trabajos que muestran que el debate a menudo no supera a líneas base sencillas. Nuestros límites: modelos 4B en 4 bits, un test de 200 imágenes con unos 3 puntos de incertidumbre, solo 82 imágenes de dev para Qwen solo, un juez diseñado después de mirar dev y muy poca potencia estadística para detectar una ganancia de 0,6 puntos.

### 17 · Plan frente a lo entregado — Peter
Este es nuestro balance frente a los objetivos del plan. Hecho: el sistema completo, el protocolo estricto, el test congelado, las ablaciones del experto, del verificador y del juez, y las pruebas estadísticas. En los sistemas de referencia: la elección al azar da 28,6 % en dev, y los dos lectores solos se midieron en dev y en test. El voto de igual costo y el voto de los dos lectores se ejecutaron en dev, 65,6 y 64,4 %, pero no en el test. Parcial o no hecho: el test tiene 200 imágenes en lugar de unas 2.000, las demás ablaciones no se ejecutaron, los fallos se rastrearon automáticamente pero no se etiquetaron a mano, y 8B cubre solo una parte de dev. Nuestro criterio de éxito no se cumple.

### 18 · Conclusión — Peter
Nuestra respuesta: con un protocolo estricto, el equipo no supera a un lector que tiene la misma evidencia. En nuestros datos, la evidencia ayuda más que el debate: el experto visual aporta 5,8 puntos en el test. Quedan el test de 2.000 imágenes, la alineación de imágenes para GoodsAD, un juez calibrado, un segundo lector más fuerte y completar la evaluación 8B, donde las primeras 100 imágenes dan 64,5 %. Es un resultado negativo, pero medido.

### 19 · Gracias — Ambos
**Peter:** El código, las configuraciones y los resultados están en GitHub.
**Charles:** Muchas gracias. Con gusto respondemos a sus preguntas.

### Preguntas probables sobre la versión 8B
- **¿Por qué 8B (64,5 %) queda por debajo de 4B (66,5 %)?** No se pueden comparar: 100 imágenes frente a 835, y no es el mismo conjunto. El intervalo de 8B, de 59,7 a 69,5, incluye la cifra de 4B.
- **¿Qué cambia en la configuración 8B?** Lectores más grandes, Gemma 4 E4B como verificador y juez, y pesos FP8 en una GPU L4 de Colab para que los modelos quepan. Mismo protocolo de una referencia y experto DINOv3.
- **¿Es útil el juez en 8B?** Acertó 41 de 89 respuestas. No tenemos una ejecución sin él sobre estas imágenes, así que no podemos afirmarlo.

---

## Français

### 1 · Couverture — Peter
Bonjour à tous. Nous sommes Peter Roque Vilchez et Charles Maxime Doudy, et voici OneRef, un système multi-agents sans entraînement pour l'inspection industrielle. Notre question : une équipe de petits modèles ouverts inspecte-t-elle mieux qu'un seul modèle, avec une seule photo de référence ? À droite, une vraie pièce de MMAD et la carte d'anomalie de notre expert visuel.

### 2 · Contexte — Peter
La tâche est simple à énoncer. On reçoit une photo d'une pièce normale, la photo de la pièce à inspecter et des questions à choix multiples : y a-t-il un défaut, où, de quel type ? Aucun entraînement, aucun texte ajouté, une seule référence par image. On évalue sur MMAD : 8 366 images, 39 670 questions, sept sous-tâches et quatre sources. SiGMA annonce 85,2 % avec une équipe d'agents, mais utilise jusqu'à 256 images normales. Quelle part de ce gain survit avec une seule ? Notre critère de réussite était fixé dans le plan : l'équipe doit battre le meilleur lecteur seul et un vote à coût égal, avec un p de McNemar inférieur à 0,05.

### 3 · Prévu et réalisé — Peter
Plusieurs choses ont changé. Nous avions prévu des lecteurs 8B sur Colab ; nos résultats principaux utilisent des lecteurs 4B sur un portable avec un GPU de 6 Go. Nous avons ajouté un juge de conflit, car avec deux votants tout désaccord est une égalité. Le test a porté sur 200 images, le 25 novembre, au lieu d'environ 2 000. Le dernier changement est le plus important : ce que nous appelions le modèle seul recevait déjà l'indice de l'expert. Nous l'avons donc séparé en deux : Qwen seul, et Qwen avec l'expert. Le système a été gelé le 19 novembre. Charles va présenter le système.

### 4 · Le système — Charles
Merci Peter. Il y a cinq étapes dans un ordre fixe. D'abord, un expert visuel fondé sur DINOv3 produit une carte d'anomalie, une région et un zoom. Ensuite, deux lecteurs, Qwen3-VL et InternVL3.5, répondent à la question. Troisièmement, un vérificateur, fait de règles et d'un modèle Gemma, peut rouvrir un conflit, une seule fois au maximum. Quatrièmement, un juge intervient uniquement quand les lecteurs ne sont pas d'accord. Enfin, un vote écrit en Python donne la réponse finale. Un seul modèle occupe le GPU à la fois : chaque agent parcourt tout le jeu de données et sauvegarde chaque image sur disque, donc après un plantage on reprend là où on s'était arrêté. Les agents échangent du JSON validé. Le coût est de 2,64 appels par question, contre un pour un lecteur seul.

### 5 · Une vraie pièce — Charles
Voici une vraie pièce du test : une bouteille contaminée, avec la question « où est le défaut ? ». Sans l'expert, Qwen dit d'abord qu'il n'y a pas de défaut, puis le place sur le rebord. Avec la carte et le zoom de l'expert, Qwen trouve le centre de l'ouverture, ce qui est juste. InternVL répond la surface extérieure, ce qui est faux. Les lecteurs divergent, le juge tranche et choisit la bonne réponse. C'est le cas le plus favorable au système.

### 6 · Réussites et échecs — Charles
Ce qui a marché : le pipeline complet a tourné sur les 835 images de dev, notre métrique concorde avec le script officiel de MMAD à moins de 0,2 point, et chaque ablation se recalcule sans GPU à partir des réponses en cache. Ce qui a échoué : InternVL renvoyait d'abord le schéma JSON au lieu des réponses, Gemma renvoyait des réponses vides avec le raisonnement activé, et une erreur serveur a interrompu un run de nuit. L'essentiel de notre temps est parti à faire respecter un format à de petits modèles.
J'ai aussi fait tourner la version 8B sur ma propre session Colab ; j'y reviens après l'analyse des erreurs.

### 7 · L'expert — Charles
L'expert seul, pour séparer pièces normales et défectueuses sur les 835 images de dev, atteint une AUROC de 0,84 sur DS-MVTec, 0,78 sur VisA, 0,62 sur MVTec LOCO et 0,51 sur GoodsAD, c'est-à-dire le hasard. À gauche, le point chaud tombe exactement sur le défaut. À droite, la référence est une autre boîte, donc toute l'image s'allume. C'est pourquoi nous désactivons le vote de l'expert sur GoodsAD.

### 8 · Quand la référence est mauvaise — Charles
C'est l'inverse de la diapositive 5. La pièce est normale, mais la seule référence est une autre bouteille. L'expert annonce une différence élevée. Qwen seul répond correctement « pas de défaut ». Avec l'indice, les deux lecteurs déclarent la pièce défectueuse. Sur des images non alignées, le score de l'expert sature, et son indice dit « élevé » pour presque toutes les pièces. Peter présente maintenant les résultats.

### 9 · Résultats sur dev — Peter
Merci Charles. Sur les 835 images de dev, soit 3 937 questions, notre système complet S arrive premier avec une moyenne de 66,5 %. Mais l'avance n'est que de 0,6 point sur Qwen avec l'expert et de 0,9 sur le vote à coût égal. Avec p égal à 0,28 face à Qwen avec l'expert, c'est dans le bruit. Sur dev, le critère de réussite n'est pas atteint.

### 10 · Trois étapes sur le test — Peter
C'est la diapositive clé, avec les mêmes 200 images de test pour les trois systèmes. Qwen seul obtient 64,5 %. Ajouter les éléments fournis par l'expert donne 70,3 %, soit 5,8 points de gain, avec p inférieur à 0,001. Ajouter toute l'équipe donne 70,1 % : aucun gain. Le dev avait montré la même allure sur 82 images.

### 11 · Test, système gelé — Peter
Dans le détail : l'expert gagne 158 questions et en perd 85. L'équipe en gagne exactement 44 et en perd 44, donc p vaut 1. Par rapport à Qwen avec l'expert, le système complet donne un peu moins de fausses alarmes, 48 % contre 53 %, pour à peu près autant de défauts manqués. Sans l'expert, Qwen répond « pas de défaut » à 82 % des pièces défectueuses. Le juge apporte 1,4 point sur le test, sans que ce soit significatif. Charles détaille agent par agent.

### 12 · L'apport de chaque agent — Charles
Sur dev, l'indice de l'expert apporte environ 7 points sur 82 images, avec p égal à 0,12, et fait passer la précision en localisation de 39,5 à 68,4 %, au prix de plus de fausses alarmes. Le juge ajoute 1,9 point, de façon significative. Le vérificateur n'ajoute que 0,2 : il rend 281 réponses justes et 173 fausses, et l'effet disparaît presque au vote. Interroger trois fois le même modèle n'aide pas. Il reste de la marge : pour 76 % des questions, au moins un des deux lecteurs a juste.

### 13 · Là où le système échoue — Charles
Nous avons retracé les 1 316 réponses fausses du dev. Pour 871 d'entre elles, soit les deux tiers, aucun lecteur n'a jamais proposé la bonne option : aucune organisation d'équipe ne peut les récupérer. Les sources les plus faibles sont MVTec LOCO, à 58,5 %, et GoodsAD, à 62,9 % : références non alignées et défauts logiques, comme des pièces manquantes. Avant la discussion, voici la version 8B que j'ai fait tourner.

### 14 · La version 8B — Charles
Nos résultats principaux utilisent des modèles 4B. En parallèle, j'ai exécuté les cinq mêmes agents avec des modèles 8B sur ma propre session Colab, sur un GPU L4 de 24 Go. Les lecteurs sont Qwen3-VL-8B et InternVL3.5-8B, et Gemma 4 E4B sert de vérificateur et de juge. L'expert reste DINOv3, avec la même calibration, et le protocole ne change pas : une seule référence, des images de dev uniquement. La principale difficulté a été la mémoire. En précision 16 bits, les lecteurs ne laissaient pas assez de place, j'utilise donc des poids FP8. Le juge a aussi échoué une fois au démarrage, faute de mémoire GPU, et j'ai ajouté un nouvel essai automatique. Comme un run complet prend de nombreuses heures, il avance désormais par paliers de 50 images : après chaque palier, la réponse de chaque votant et les scores sont sauvegardés sur Drive, et un run interrompu reprend là où il s'était arrêté.

### 15 · Premier résultat 8B — Charles
Voici les deux premiers paliers : 100 images de dev. Le pipeline complet obtient 64,5 %, avec un intervalle à 95 % de 59,7 à 69,5. Le lecteur A, Qwen, obtient 65,5 %, et le lecteur B 59,4 %. L'équipe est donc un point sous son meilleur lecteur, très à l'intérieur de l'incertitude : on ne peut conclure ni à un gain ni à une perte. À noter que les deux lecteurs reçoivent l'indice de l'expert. Le juge a eu juste sur 41 réponses sur 89, sur des questions où les lecteurs divergeaient. Par sous-tâche, le système est le plus fort en classification d'objet, 84,8 %, et en analyse de défaut, 75,0 %, et le plus faible en classification de défaut, 43,3 %, et en localisation, 55,2 %. Pour la localisation, une hypothèse à tester est la règle du vérificateur qui pousse les lecteurs vers la région de l'expert, même quand cette région est fausse. Ces chiffres ne se comparent pas à ceux de la 4B, car les images diffèrent. Peter va maintenant discuter l'ensemble des résultats.

### 16 · Discussion — Peter
Nous attendions qu'une équipe de petits modèles différents batte un lecteur seul, comme le suggère SiGMA. Nous obtenons une petite avance non significative sur dev, et une égalité sur le test face à un lecteur qui reçoit les mêmes éléments. Face à un lecteur sans ces éléments, le système gagne nettement : 70,1 contre 64,5. Cela rejoint des travaux montrant que le débat ne bat souvent pas des baselines simples. Nos limites : des modèles 4B en 4 bits, un test de 200 images avec environ 3 points d'incertitude, seulement 82 images de dev pour Qwen seul, un juge conçu après avoir observé le dev, et une puissance statistique très faible pour détecter un gain de 0,6 point.

### 17 · Prévu et livré — Peter
Voici notre bilan par rapport aux objectifs du plan. Fait : le système complet, le protocole strict, le test gelé, les ablations de l'expert, du vérificateur et du juge, et les statistiques. Pour les systèmes de référence : le choix au hasard donne 28,6 % sur dev, et les deux lecteurs seuls ont été mesurés sur dev et sur test. Le vote à budget égal et le vote des deux lecteurs ont été exécutés sur dev, 65,6 et 64,4 %, mais pas sur le test. Partiel ou non fait : le test compte 200 images au lieu d'environ 2 000, les autres ablations n'ont pas été lancées, les échecs ont été tracés automatiquement mais pas étiquetés à la main, et la 8B ne couvre qu'une partie du dev. Notre critère de réussite n'est pas atteint.

### 18 · Conclusion — Peter
Notre réponse : sous un protocole strict, l'équipe ne bat pas un lecteur qui dispose des mêmes éléments. Dans nos données, apporter des éléments aide plus que débattre : l'expert visuel apporte 5,8 points sur le test. Il reste le test sur 2 000 images, l'alignement des images pour GoodsAD, un juge calibré, un second lecteur plus fort, et la fin de l'évaluation 8B, dont les 100 premières images donnent 64,5 %. C'est un résultat négatif, mais mesuré.

### 19 · Merci — Les deux
**Peter :** Le code, les configurations et les résultats sont sur GitHub.
**Charles :** Merci de votre attention. Place à vos questions.

### Questions probables sur la version 8B
- **Pourquoi la version 8B (64,5 %) est-elle sous la 4B (66,5 %) ?** On ne peut pas les comparer : 100 images contre 835, et pas le même ensemble. L'intervalle de la 8B, de 59,7 à 69,5, contient le chiffre de la 4B.
- **Qu'est-ce qui change dans la configuration 8B ?** Des lecteurs plus gros, Gemma 4 E4B comme vérificateur et juge, et des poids FP8 sur un GPU L4 de Colab pour que les modèles tiennent. Même protocole à une référence et même expert DINOv3.
- **Le juge 8B est-il utile ?** Il a juste sur 41 réponses sur 89. Nous n'avons pas de run sans lui sur ces images, donc nous ne pouvons pas le dire.
