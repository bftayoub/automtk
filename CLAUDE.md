# Chaîne TikTok / Reels / Shorts : vulgarisation scientifique (maths, IA, physique)

Vidéos verticales 9:16 en Manim Community et ElevenLabs. Ces règles sont permanentes et s'appliquent à chaque épisode. Pour en lancer un : `/video <sujet>`.

## Repères du projet

| Chemin | Rôle |
|---|---|
| `core/theme.py` | Palette, positions fixes, `Badge`, `card`, `label`, `equation`, `fit_safe` |
| `core/short_scene.py` | `ShortScene` : mode audio, identité vocale, calage sur la voix, titres, SFX, safe zone |
| `core/elevenlabs_v4.py` | `ElevenLabsV4Service` : appel payant et cache de la voix |
| `core/sync.py` | `SpeechClock` : retrouve l'instant où chaque mot est prononcé ; `WithPauses` : respirations |
| `config/manim_dev.cfg`, `config/manim_prod.cfg` | Rendus 540×960 à 30 fps et 1080×1920 à 60 fps |
| `scripts/controle.py` | Contrôle automatique d'un script (durée mesurée) ou d'un rendu dev, avec planches d'images |
| `scripts/prononciation.py` | Vérifie les sons de la voix payée, gratuitement : mots à risque, sigles hachés, « tch », accent étranger ; second avis avec `--avis` |
| `scripts/export_final.py` | Fichiers à publier : volume sonore, sous-titres, archive de la voix |
| `assets/sfx/` | SFX, régénérables avec `python scripts/generate_sfx.py` |
| `assets/logos/` | Logos ChatGPT, Claude et Gemini, en tracés d'une seule couleur |
| `episodes/epXX_<nom>/` | `script.md`, `scene.py`, `debug_frames/` (non commité) |

---

## 0. Retours déjà reçus : les appliquer dès la première version

Ces défauts ont coûté plusieurs allers-retours sur les épisodes 1 à 4 ; l'épisode 5, écrit avec ces règles, n'a demandé aucune correction. Un nouvel épisode ne doit en reproduire aucun. Chaque nouveau retour de l'utilisateur s'ajoute ici. En cas de contradiction, ce bloc prime sur les suivants.

### Écriture

| Défaut signalé | Règle | Vérifié par |
|---|---|---|
| Cours « pas clair du tout » (règle abstraite, nombres sans raison d'être), puis « de la bouse » une fois simplifié à l'excès (un neurone qui « compte des points » pour reconnaître un tigre) : les deux premiers scripts de l'épisode 4 | **Ne rien supposer connu, mais donner le vrai cours** : le vrai vocabulaire (perceptron, entrées, poids, seuil, couches, gradient), défini au passage, et le vrai calcul. Chaque notion dit à quoi elle sert, et le dessin montre ce que fait le calcul | faire lire la voix seule à un agent neuf : il doit réexpliquer chaque notion et citer les phrases condescendantes |
| Exemple plaqué sur le sujet (« chaque vidéo devient un point » pour parler de réseaux de neurones) : « on ne sait pas de quoi tu parles » | **Ne pas forcer un exemple.** Si le sujet se dessine, montrer le sujet lui-même dès la première phrase, et dire à quoi il sert. N'introduire un objet (point, couleur, axe) qu'au moment où il sert, en disant exactement ce qu'il représente. | faire lire la voix seule à un agent neuf, sans lui décrire le dessin |
| Cas particulier choisi par Claude (deux entrées, trois lignes qui forment un triangle), au centre de la vidéo et présenté comme « un vrai réseau » : « un exemple arbitraire, comme si c'était l'architecture de base » | **Pour un « c'est quoi X ? », expliquer la structure générale** : ses parties, ce que fait chacune, comment l'ensemble fonctionne. Les tailles restent quelconques (« … » sur le dessin, indices jusqu'à `n`). Un exemple se limite à quelques mots (« comme les pixels d'une photo ») | demander aussi à l'agent neuf ce qui est présenté comme général alors que c'est un cas particulier |
| Exemples multipliés (un pion d'échecs, puis un cours de danse) pour dire la même chose | **Un seul support visuel du début à la fin.** Pas de second univers : l'idée se montre avec l'objet de l'accroche. Si l'objet mathématique se dessine directement (une flèche), il se passe d'analogie | relecture |
| Trop de temps sur des exemples avant de parler maths | **L'idée du cours en une phrase dans les 10 premières secondes** (relecture), et l'Acte 3 avant 30 s | `controle.py` |
| Règle montrée dans un cas particulier (dimension 2) et présentée comme générale | Dire le cadre au moment de la règle (« Sur un plan, deux nombres suffisent »). Dire « ici » pour ce qui ne vaut que dans l'exemple (« un nombre de plus, ici la profondeur »). Puis **généraliser en une ou deux phrases** avant l'image finale (la 3D, puis cent ou mille nombres) | relecture |
| Chute qui annonce le prochain épisode | **La fin reste sur le cours du jour** : généralisation, puis image finale. Pas d'annonce ni de lien vers un autre sujet | `controle.py` |
| Vidéo beaucoup trop longue (2 min 48) | **Moins de 2 minutes, toujours.** Couper les redites, jamais une étape du raisonnement | `controle.py` |
| Vidéo « trop dense en informations » (première vidéo sur l'effet Doppler : 16 textes, la formule, un calcul, l'hydrogène, 30 000 km/s et la loi de Hubble en 1 min 59) : « aère un peu plus la vidéo et concentre-toi sur l'essentiel » | **Une seule ligne d'idées, du titre à la conclusion.** Couper tout ce dont elle peut se passer, même juste et bien expliqué (formule, preuve chiffrée, nom de loi). Environ une seconde sans voix entre deux idées, pendant que l'image continue de bouger, et deux ou trois mots à l'écran au plus. Ici : 12 textes, 1 000 caractères, 1 min 15 | pour chaque texte, se demander si la conclusion se comprend encore sans lui |
| Passage de l'explication à l'exemple trop brusque | **Annoncer chaque changement de sujet** par une courte phrase (« Maintenant, additionnons deux vecteurs. ») et par un objet qui passe d'une scène à l'autre | relecture |
| Faux suspense (« un petit mystère ») | Dire simplement ce qu'on fait. Pas de « mystère » ni de « secret » quand il n'y a rien de mystérieux | `controle.py` les liste |
| Objection inventée (« elle recopie bien des phrases trouvées sur Internet ? Non ! ») que presque personne ne pense, juste pour rebondir dessus | **Ne poser un blocage que s'il est vraiment répandu.** Sinon, dire directement ce qui se passe, sans fausse question ni « Non ! », même si le plan prévoit un blocage à démonter | `controle.py` les liste |
| Terme trop large, donc trompeur (« l'IA » pour parler des LLM) | **Nommer l'objet exact dès le début**, le définir avec des exemples connus (ChatGPT, Claude, Gemini), puis garder ce terme jusqu'à la fin | relecture |
| Spectateur pris pour un débile | Ne supposer aucune connaissance du domaine, mais **ne pas détailler une évidence** (« Total : dix. On divise : sept sur dix. ») : une étape de calcul simple se dit en une phrase | relecture |
| Périphrase à la place du mot juste (« une liste de nombres » pour un vecteur) | **Dire le vrai nom, et le définir au passage** en quelques mots : « un vecteur, en gros une liste de nombres » | relecture |
| Notion du titre nommée sur un exemple, jamais définie (« sa sirène devient plus grave : c'est l'effet Doppler »), premier script sur l'effet Doppler : « t'as pas clairement défini l'effet Doppler » | **Définir la notion du titre en une phrase complète, juste après l'avoir nommée** : ce qui change, dans quel cas, et ce qui ne change pas (« le même son t'arrive plus aigu quand sa source s'approche, et plus grave quand elle s'éloigne »). Un exemple suivi de « c'est X » n'est pas une définition | demander à l'agent neuf de définir la notion du titre en une phrase, et de citer celle du script qui la lui a apprise |
| Digression (le lait que les chats digèrent mal, le LLM qui peut se tromper) dans une vidéo sur le fonctionnement | **Chaque beat répond à la question du titre.** Couper la mise en garde ou l'anecdote qui n'explique pas le mécanisme, même si elle est vraie | relecture |
| Conclusion qui rejoue l'exemple de l'accroche, déjà vu pendant toute la vidéo (« Alors, le chat boit du… quoi ? ») | **Finir sur ce que l'idée explique dans la vie du spectateur** (« Voilà pourquoi la réponse de ChatGPT s'affiche petit à petit »), avec une image nouvelle. Ne reprendre la question du début que si sa réponse a changé entre-temps | relecture |

### Image et voix

| Défaut signalé | Règle | Vérifié par |
|---|---|---|
| Pas assez dynamique | Aucun moment figé de plus de 1,5 s. Une image qui bouge à chaque groupe de mots | `controle.py` |
| Phrases qui s'enchaînent sans respirer | Arrêt marqué après chaque question, chaque longue phrase et chaque fin de beat | automatique (`core/sync.py`) |
| Mots mal prononcés, découverts par l'utilisateur dans la vidéo finale (« tout » pour « touSS », « elle elle amme » puis « L - L - M » pour LLM, « tchat GPT ») | **Aucun rendu final avant d'avoir vérifié chaque mot à risque sur l'audio payé.** Méthode et écritures connues : « Prononciation », bloc 4 | `prononciation.py` |
| Marques citées en texte seul (ChatGPT, Claude, Gemini) | **Montrer le logo, avec le nom dessous.** Tracés dans `assets/logos/`, en couleur `TEXT` ; carte prête dans `episodes/ep03_llm/phrase.py` (`brand`) | relecture |

### Ce qui a plu, à refaire

L'épisode 2 a été jugé parfait, et l'épisode 3 aussi, prononciation mise à part. Ce qui distingue l'épisode 2 de son premier script, refusé :

- **L'accroche est une question à laquelle le spectateur peut répondre** (« Combien de vecteurs vois-tu ? »), et la réponse surprend.
- **L'idée du cours arrive à 5 secondes**, en une phrase (« C'est un déplacement. »).
- **Le blocage classique est posé avec les mots d'un élève**, puis démonté par un « Non ! » que l'image montre (une punaise qui saute).
- **La dernière phrase reprend la question du début** et la dernière image revient à la première : la vidéo boucle. À réserver aux cas où la réponse surprend encore : sur l'épisode 3, c'était « trop répétitif ».

Ce que l'épisode 3 ajoute, pour un sujet « comment ça marche » :

- **Le spectateur fait lui-même ce que fait la machine** dans les premières secondes (compléter « le chat boit du… »), puis on nomme la machine.
- **Le même objet porte tout** : la phrase, sa case vide et dix points qui changent de place, de l'accroche au calcul.
- **La conclusion explique une chose déjà vue** par tout le monde (la réponse qui s'affiche petit à petit).

Ce que l'épisode 4 ajoute, pour un sujet « c'est quoi X ? » (script accepté au cinquième essai, vidéo jugée parfaite dès la première version) :

- **L'objet lui-même est à l'écran du début à la fin**, d'abord entier, puis une de ses parties agrandie, puis entier de nouveau.
- **Chaque mot du cours arrive avec le geste qu'il désigne** : un poids épaissit un lien, un biais relève la jauge, l'erreur remplit une barre.
- **La même image explique ce qui se passerait sans une étape** (sans activation, les couches s'écrasent en une seule).

Ce que l'épisode 5 ajoute, pour un sujet « comment résoudre ou calculer X ? » (script accepté dès la première proposition, vidéo jugée parfaite) :

- **L'accroche est une devinette dont la réponse spontanée est fausse** (« Combien coûte la balle ? »). On teste cette réponse à l'écran, sans se moquer (« Tu as dit un euro ? », jamais « Raté ! »), et la bonne arrive par le calcul.
- **Le support visuel obéit lui-même à la règle** : une balance dont le pivot est le signe « = ». Elle penche dès qu'on oublie un côté.
- **Le raccourci appris en classe vient après la vraie règle** (« on dit souvent qu'il change de côté et de signe : en fait, c'est cette soustraction »), et l'image montre ce qui bloque.
- **La généralisation réutilise les mêmes nombres** (`3x = x + 1` retombe sur `2x = 1`, déjà résolu) : rien de nouveau à comprendre, sauf la règle.
- **Une image drôle pour l'objet principal** : l'utilisateur en a fourni une sur les épisodes 4 (chat barbu) et 5 (oiseau en balle de tennis). Avec la vidéo dev, lui demander s'il en a une pour l'objet le plus visible. Sur l'épisode 11, il a voulu le chat barbu au volant de l'ambulance, « subtil » : l'image se glisse dans l'objet, sans l'agrandir et sans contour.

### Façon de travailler

- **Une modification demandée = cette modification seulement.** Ne toucher à rien d'autre, et ne montrer que les lignes qui changent.
- **Aller à l'essentiel** : le script une seule fois, dans un tableau, sans le répéter sous une autre forme.
- **Un feu vert conditionnel suffit** (« si aucun défaut, génère la voix, puis le rendu final et l'export ») : dès que la condition est remplie, enchaîner toutes les étapes citées sans redemander. Si elle ne l'est pas, s'arrêter avant toute dépense.
- **Un feu vert pour N caractères s'arrête à N.** Payer passage par passage, mesurer, et s'arrêter dès qu'une mesure est mauvaise. Dire ensuite ce qui a été dépensé, prises ratées comprises.
- **Ne refaire que le passage fautif**, jamais toute la voix. Avant de repayer, voir si une prise réussie du même mot peut être montée.

---

## 1. Identité de la chaîne et direction artistique

**Positionnement** : vulgarisation visuelle qui combine trois références.
- **3Blue1Brown** : rigueur, morphings fluides, couleur sémantique.
- **Kurzgesagt** : formes géométriques propres aux coins arrondis, palette vibrante.
- **ScienceClic** : clarté immédiate.

**Palette verrouillée.** Ne JAMAIS utiliser `#000000` ni dévier de ces valeurs. Toujours importer les constantes de `core/theme.py`, jamais d'hexadécimal ni de couleur Manim (`BLUE`, `RED`…) dans un épisode.

| Constante | Hex | Sens |
|---|---|---|
| `BG` | `#100B1D` | fond |
| `SURFACE` | `#1B1430` | cartes, badges |
| `BORDER` | `#322654` | contours neutres |
| `TEXT` | `#F4F2FA` | texte principal |
| `MUTED` | `#8E86A8` | texte secondaire |
| `CYAN` | `#38BDF8` | donnée initiale, hypothèse, rang n |
| `AMBER` | `#FBBF24` | élément déclencheur, terme ajouté, déclic |
| `EMERALD` | `#34D399` | validation ✓, preuve, résultat atteint |
| `CORAL` | `#FB7185` | contre-exemple, erreur, blocage |

**Cohérence sémantique obligatoire** : un même objet garde la même couleur dans l'algèbre et dans le dessin. Si les carrés ajoutés sont `AMBER`, le `2n+1` de la formule est `AMBER`.

---

## 2. Règles strictes d'écriture des scripts (accessibilité maximale)

Chaque script doit être 100 % fluide et compréhensible, même pour un élève ou un spectateur en difficulté en maths.

### Référence de qualité

Avant d'écrire tout nouveau script, relire `episodes/ep02_vecteurs/script.md` : c'est le modèle de référence (clarté, rythme, séparation des 4 actes, accessibilité). Pour un sujet « comment ça marche », lire aussi `episodes/ep03_llm/script.md` ; pour un « c'est quoi X ? », `episodes/ep04_reseau_neurones/script.md` ; pour une méthode de calcul, `episodes/ep05_equations/script.md`. `episodes/ep01_recurrence/script.md` reste utile pour une démonstration pas à pas, mais sa mise en route est trop longue (43 s avant l'Acte 3) et il utilise deux supports visuels : ne pas l'imiter sur ces deux points.

### Structure obligatoire en 4 actes étanches (ne jamais mélanger les couches)

1. **Acte 1 — Accroche concrète.** Immédiate, dès la 1re seconde, jamais de « Bonjour à tous ». Un visuel ultra-simple, sans aucun jargon, et si possible une question à laquelle le spectateur peut répondre.
2. **Acte 2 — Idée intuitive, en quelques secondes.** Faire comprendre l'idée globale avec l'objet déjà à l'écran, sans aucune lettre mathématique ni formule. Une image du quotidien seulement si cet objet ne suffit pas, et jamais en plus d'un autre exemple.
3. **Acte 3 — Traduction en règle mathématique générale.** Énoncer clairement ce que l'idée signifie *en général* en maths, avant de revenir à l'exemple. S'il existe un blocage vraiment répandu sur ce concept, le désamorcer explicitement ; sinon, ne pas en inventer un.
4. **Acte 4 — Application pas à pas, généralisation, conclusion.** Montrer le pont exact entre le visuel et la formule, dire en une ou deux phrases jusqu'où la règle s'étend, puis conclure par une image mémorable : ce que l'idée explique dans la vie du spectateur, ou l'accroche si sa réponse surprend encore.

### Longueur et rythme

- **Durée** : viser 1 min 45 à 1 min 55. `controle.py --script` la mesure avec la voix gratuite, respirations comprises : c'est cette mesure qui fait foi, pas le nombre de caractères. Les questions et les phrases courtes ajoutent des pauses, et 1 806 caractères ont déjà donné 122 s. La vraie voix est un peu plus rapide : 118 s en dev, 113 s en final sur l'épisode 5.
- **Repère de départ** : 1 600 à 1 700 caractères de voix, 1 850 au maximum.
- **Un beat = une idée** : 180 caractères au maximum. Une phrase, ou un groupe avant deux-points, tient en 105 caractères.
- **Pas de rappel** de ce qui vient d'être montré quelques secondes plus tôt.

### Transitions

- Entre l'accroche et l'idée, entre deux notions, entre la règle et son application : une phrase courte dit où l'on va.
- Lire bout à bout la dernière phrase d'un beat et la première du suivant. Si le lien ne s'entend pas, il manque une transition.
- La promesse de l'accroche et la phrase qui la suit doivent parler de la même chose.

### Règles d'écriture

- **Définir avant d'utiliser** : tout mot du cours est expliqué en une phrase avant de servir (« le numéro d'un domino s'appelle le rang »).
- **L'image, puis la formule** : décrire d'abord ce qu'on voit (« n carreaux à droite, n en haut, et un dans le coin »), puis donner l'écriture (« ça fait deux n plus un »).
- **Concret avant le jargon** : on montre l'action visuellement *avant* de prononcer le mot savant.
- **Oral 100 % humain, formalisme à l'écran** : ne jamais dicter de notations intimidantes (« pour tout n appartenant à N », « P de n »…). L'oral reste conversationnel pendant que les notations propres s'affichent.
- **Préparation silencieuse** : tout ingrédient mathématique utilisé dans la preuve finale (par exemple `2n+1`) est visuellement semé dès l'exemple de l'Acte 1. Rien ne sort de nulle part.
- **Formatage ElevenLabs** : dans `audio_text`, écrire tous les nombres et toutes les formules en toutes lettres (par exemple `deux ènne plus un` si la lettre isolée `n` pose souci à la prononciation). Phrases courtes et bien ponctuées.
- **Mots à risque** : repérer dès le script les sigles, marques, mots étrangers, lettres et mots ambigus, et choisir leur écriture avec le tableau « Prononciation » du bloc 4. `mot{prononciation}` impose ce que dit la voix, et les sous-titres gardent le mot normal.

### Auto-critique obligatoire « œil d'élève en difficulté »

Avant de soumettre un script, relis chaque phrase en te mettant strictement à la place d'un élève ou d'un spectateur qui a des difficultés en maths. Vérifie impérativement :

1. Aucun saut logique ni mélange entre une métaphore et un calcul dans la même phrase.
2. La règle mathématique générale est toujours expliquée simplement *avant* de l'appliquer à un exemple chiffré.
3. Chaque blocage vraiment répandu est nommé et démonté explicitement, et aucun n'est inventé.
4. Tout ingrédient qui apparaît dans une preuve finale a été semé visuellement dès l'exemple du début.
5. Zéro jargon ou notation intimidante prononcée à l'oral avant d'avoir été vue à l'écran.
6. Chaque « le », « il » ou « les trois » désigne une chose évidente. Sinon, répéter le nom (« Pour décrire un vecteur », pas « Pour le décrire »).
7. Chaque opération faite sur l'exemple a été annoncée dans la règle générale (« on ajoute les coordonnées » avant « trois plus un »).

Si une seule phrase peut perdre un débutant, réécris-la avant de me présenter le script.

**Lecture à l'aveugle, avant de montrer le script.** Donner la voix seule, numérotée, à un agent neuf qui joue un élève de 14 ans en difficulté, exigeant sur le ton. Lui interdire tout outil et tout fichier. Lui demander :

- de réexpliquer chaque notion avec ses mots, et de dire s'il devine ;
- les numéros où il est perdu, et les mots flous (« le », « ça ») ;
- les phrases condescendantes, artificielles ou trop écrites ;
- les erreurs, et ce qui est présenté comme général à tort ;
- de **résoudre un autre exercice** avec ce que le texte lui a appris, et de dire à quelle étape il lui a manqué quelque chose. C'est la question la plus utile.

Réécrire, puis recommencer avec un nouvel agent jusqu'à ce qu'il ne soit plus perdu : il a fallu trois lectures sur l'épisode 5. Trier ses remarques : il ne voit pas l'image, et toutes ne se valent pas.

Relis ensuite les tableaux du bloc 0 ligne par ligne, puis lance `python scripts/controle.py episodes/<ep> --script`. Tant qu'il n'est pas enregistré, le script peut être contrôlé depuis un dossier temporaire.

---

## 3. Contraintes techniques Manim Community 9:16

### Rendu

Syntaxe strictement **Manim Community Edition**, jamais ManimGL.

Ne JAMAIS utiliser `-ql` ou `-qh` : ils cassent le ratio 9:16 (`ShortScene` refuse alors de démarrer). Toujours lancer depuis la racine du projet :

```bash
manim -c config/manim_dev.cfg episodes/<ep>/scene.py <SceneName>
```

```bash
manim -c config/manim_prod.cfg episodes/<ep>/scene.py <SceneName>
```

### Safe zone TikTok stricte (`frame_width = 8`, `frame_height ≈ 14.22`)

- Tout texte, badge et formule reste strictement dans `x ∈ [-3.5, +2.7]` et `y ∈ [-3.2, +5.0]`.
- Cette zone n'est **pas** centrée sur l'écran : son axe est `x = -0.4` (`SAFE_X`). Ne jamais centrer un texte avec `ORIGIN` ou `to_edge`.
- Hiérarchie verticale fixe, une constante par étage :

| Étage | Hauteur | Constante |
|---|---|---|
| Titre ou badge court | `y ≈ 4.5` | `TITLE_POS` |
| Équation unique (tiers supérieur) | `y ≈ 2.2` | `EQUATION_POS` |
| Animation géométrique | `y ≈ -0.6` | `STAGE_POS` |

### Lisibilité mobile

- `MathTex` entre `font_size=44` et `60`.
- Maximum UNE ligne d'équation active à la fois : la transformer en place avec `TransformMatchingTex`, ne jamais empiler.
- Zéro chevauchement toléré. Si nécessaire : `scale_to_fit_width(6.0)`, ou `fit_safe(mob)` qui réduit sans jamais agrandir.
- Si `fit_safe` fait passer une équation sous l'équivalent de `font_size=44`, la raccourcir ou la découper.

### Rythme TikTok

- Mouvement dès la frame 1.
- `run_time` entre `0.4` s et `1.2` s, avec `rate_functions.ease_out_cubic` (`EASE_OUT`) ou `smooth` (`SMOOTH`).
- `self.wait()` de `0.1` s à `0.25` s maximum, `0.4` s sur le déclic.
- Toujours caler les animations sur `tracker.duration` dans chaque bloc `with self.voiceover(...) as tracker:`. `self.rt(tracker, 0.3)` donne 30 % de la durée de la voix, borné entre 0.4 et 1.2 s.
- À la sortie du bloc, Manim attend en silence la fin de la voix. Pendant cette respiration, prévoir un petit mouvement qui a du sens (l'élément nommé s'agrandit, un domino penche).
- **Jamais deux animations sur le même objet dans un même `play`** (le faire tomber et le faire sortir, par exemple) : l'une annule l'autre et l'objet reste à l'écran. Enchaîner deux `play`.
- Quand un texte en remplace un autre au même endroit : `EARLY` pour la sortie, `LATE` pour l'entrée, sinon les deux se superposent.
- Chaque beat a son titre court en haut, et jamais d'écran vide plus d'une demi-seconde.
- Une étiquette posée sur un dessin quadrillé a besoin d'un fond uni pour rester lisible.

### Pièges déjà rencontrés

Le contrôle automatique ne les voit pas : les chercher sur les planches.

- **Objet qui reste à l'écran** : un groupe dont les morceaux sont entrés un par un se retire avec `self.remove(*groupe)`, pas `self.remove(groupe)`.
- **Objet qui apparaît au mauvais endroit** : créer un `always_redraw` juste avant de le montrer. Créé plus tôt, il apparaît dans son ancienne position.
- **Écran vide entre deux tableaux** : garder au moins un objet qui passe de l'un à l'autre, plutôt que tout sortir puis tout entrer.
- **Étage de l'équation vide** pendant plusieurs secondes : y écrire une forme simple de ce que dit la voix (« 3 à droite, 1 vers le haut », `A → B → C`), qui devient ensuite la formule.
- **Dessin qui dit autre chose que la voix** : des copies qui se touchent ressemblent à une addition. Les espacer.
- **Équation décentrée** parce qu'elle attend sa suite : centrer ce qui est visible, puis glisser quand la suite arrive.
- **3D** : la profondeur sort vers le spectateur, avec un sol quadrillé et une boîte autour de l'objet. Vérifier que l'objet ne cache aucune de ses dimensions.
- **Phrase trop courte pour ses animations** : le contrôle avec une voix 20 % plus rapide le signale (`RETARD`). Regrouper deux animations plutôt que les accélérer.
- **Groupe qui bat et déborde** : agrandir une rangée entière l'écarte aussi, et elle touche ses voisins. Faire battre chaque élément sur place.
- **Carte vide qui attend son texte** : écrire le contenu dès que la voix nomme la carte, et garder l'ancien texte jusqu'à l'arrivée du nouveau.
- **Mot qui se déforme en voyageant** d'un endroit à l'autre : le départ et l'arrivée doivent avoir exactement les mêmes lettres, sans virgule en plus.
- **Objet clignotant qui reste visible quand il devrait disparaître** : le faire clignoter par l'épaisseur du trait, pas par l'opacité.
- **Image (`ImageMobject`)** : elle va dans un `Group`, pas un `VGroup`, et ne supporte pas `become` : utiliser `place` de l'épisode 4. Recadrer une capture d'écran avant de s'en servir (logos, boutons, messages).
- **Image fournie par l'utilisateur** : la détourer, puis ajouter un fin contour de la couleur de l'objet qu'elle remplace (`balle.png` de l'épisode 5, en `CYAN` comme `x`). Vérifier qu'elle se reconnaît encore à sa plus petite taille. Elle ne se déforme pas en bloc : faire un fondu sur place (`_become`).
- **Dessin qui contredit la règle** : une balance reste droite alors qu'un plateau est vide, ou montre `x` seul pendant que l'équation affiche `x + a = b`. À chaque étape, relire le dessin comme si l'équation n'était pas là.
- **Fondu qui ne marche pas** sur un objet redessiné à chaque image (vagues, courbe qui défile, halo) : son `updater` annule le fondu, et il disparaît d'un coup. L'effacer par un réglage à lui (`level` dans l'épisode 11).
- **Trou dans une équation réutilisée** : `ReplacementTransform` déplace les morceaux de l'ancienne. Pour revenir à une équation déjà montrée, en créer une neuve.
- **Point parasite au milieu de l'écran** : un morceau transformé vers un groupe vide finit à l'origine. Le sortir en fondu.
- **Signe qui se déforme** entre un `Text` et un `MathTex` : garder le même type, ou passer de l'un à l'autre en fondu.
- **Objet caché derrière un autre** (un `x` derrière la pile de pièces) : le poser au-dessus ou à côté, jamais derrière.
- **Taille ou épaisseur qui change toute seule** : `self.width` et `self.height` sont les dimensions de l'objet dans Manim. Ne jamais y ranger une épaisseur de trait.
- **Animation image par image (`updater`) qui saute** : Manim reprend parfois une animation de son cache. Mettre `config.disable_caching = True` en tête de la scène.
- **Univers en carré** : un quadrillage qui rétrécit finit par montrer ses coins, comme si l'Univers avait des bords. Le découper en disque.
- **Étiquette trop petite** : regarder une image à 540 pixels de large, la taille d'un téléphone. S'il faut plisser les yeux, agrandir ou enlever du texte.

### Squelette d'un épisode

La ligne `sys.path.insert` est indispensable : sans elle, Manim ne trouve pas `core`. Donner à chaque épisode un nom de classe unique : tous les rendus vont dans `media/videos/scene/`.

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *

from core.short_scene import ShortScene
from core.theme import *


class NomEpisode(ShortScene):
    SHOW_SAFE_ZONE = True

    def construct(self):
        self.beat_01_hook()
        self.clear_stage()  # vide l'écran sans effacer le calque de safe zone

    def beat_01_hook(self):
        carre = Square(color=CYAN).move_to(STAGE_POS)
        self.add(carre)  # quelque chose à l'écran dès la première image
        with self.say("Voici un carré de côté n. Ses quatre côtés sont égaux."):
            self.sfx("pop")
            self.play(*self.swap_title(Badge("Un carré", CYAN)), carre.animate.scale(1.2), run_time=0.4)
            self.keep_alive("Ses quatre", carre)  # fait battre le carré jusqu'à ces mots
            self.until("Ses quatre", lead=0.1)  # attend que la voix y arrive
            self.play(*self.swap_title(Badge("4 côtés égaux", EMERALD)), run_time=self.rt_to("égaux"))
```

### Caler l'image sur la voix

- `self.say(texte)` : comme `voiceover`, mais un `n` isolé est lu `ènne` tandis que les sous-titres gardent `n`.
- `self.until("mots", lead=0.1)` : attend que la voix atteigne ces mots. Les repères se suivent dans l'ordre du texte. Fonctionne avec gTTS comme avec ElevenLabs, sans régler les temps à la main. Un `RETARD` dans le terminal signale des animations trop longues pour la phrase.
- `self.rt_to("mots", part)` : `run_time` qui remplit cette part du temps restant avant ces mots, borné entre 0.4 et 1.2 s.
- `self.swap_title(Badge(...))` : animations qui remplacent le titre du beat, sans que les deux se superposent.
- `self.keep_alive("mots", objet…)` : fait battre ces objets jusqu'à l'approche de ces mots. À utiliser dès qu'un trou dépasse une seconde.
- `self.add_ambience()`, au début de `construct` : fond très discret qui dérive, pour que l'image ne soit jamais figée.
- `self.exits(*a_garder)` : animations de sortie de tout l'écran, à combiner avec les entrées suivantes pour éviter un écran vide.
- Un arrêt plus marqué suit automatiquement chaque question (0,8 s), chaque longue phrase (0,65 s à partir de 45 caractères) et chaque fin de texte (0,6 s). Il est ajouté dans une copie de l'audio : le régler dans `core/sync.py` ne refacture rien.
- Faire apparaître un mot savant ou une notation à l'écran juste avant qu'il soit prononcé (`lead` de 0.2 à 0.4 s).

### Mettre au point plus vite

- Découper `construct` en parties avec la variable `ACTES`, comme `episodes/ep02_vecteurs/scene.py` : `ACTES=3 manim …` ne rend que la partie 3.
- Rendre plusieurs parties en même temps, chacune avec son `--media_dir`. Si l'une échoue sur `JSONDecodeError` ou `FileExistsError`, la relancer : deux rendus ont touché le cache de la voix gratuite au même instant.
- `episodes/ep02_vecteurs/fleches.py` contient des pièces réutilisables pour la géométrie : quadrillage, flèche redessinable, colonne de coordonnées, lettre sur pastille, vue 3D.
- `episodes/ep03_llm/phrase.py` contient des pièces pour les textes et les probabilités : mots sur tuiles, case vide, blocs de points, tirage au sort, curseurs de réglage, vecteurs, bulle, étapes reliées par des flèches, cartes avec logo.
- `episodes/ep04_reseau_neurones/reseau.py` contient des pièces pour les réseaux et les courbes : réseau en couches dont les liens sont les poids, neurone agrandi avec sa jauge, courbe avec un point qui la lit, pente d'erreur et sa bille, photo en pixels, carte avec image.
- `episodes/ep05_equations/balance.py` contient des pièces pour les équations et l'argent : balance qui penche et oscille (`tilt`, `sway`), blocs `x` et nombres, pièces et piles d'euros, étiquette de prix. Dans `scene.py`, `_write(nouvelle, {0: 0, 1: 2})` réécrit une équation en disant quel morceau devient lequel.
- `episodes/ep11_doppler/ondes.py` contient des pièces pour les ondes et l'Univers : vagues en cercles autour d'une source mobile (`Waves`, resserrées devant par simple calcul), ambulance et son conducteur, onde colorée selon son étirement (`LightWave`), arc-en-ciel avec les traits de l'hydrogène (`Spectrum`), quadrillage de galaxies qui grandit (`Cosmos`).

### SFX

`self.sfx("pop")`, avec `time_offset` et `gain` en option. Fichier absent : un avertissement, puis le rendu continue sans ce son.

Sons disponibles : `whoosh_soft` et `swish` (déplacements), `pop` (apparition), `tick` (comptage), `clack` (pièce posée), `thud` (chute, échec), `lock_click` (verrouillage, preuve), `chime_warm` (déclic, réussite), `sirene_doppler` (sirène qui passe devant l'auditeur à 1,1 s, vrai effet Doppler).

---

## 4. Gestion audio et économie de crédits ElevenLabs

> **RÈGLE IMPÉRATIVE. Tu as strictement interdiction de lancer un rendu avec `AUDIO_MODE=prod` ou d'appeler l'API ElevenLabs sans mon feu vert explicite dans le chat.** Tous tes tests, rendus dev et extractions `debug_frames/` doivent tourner exclusivement en mode `dev` (gTTS).
>
> Un feu vert vaut pour le rendu demandé, pas pour les suivants. Valider un script ou une mise en page n'est pas un feu vert pour la prod. Un feu vert conditionnel est valable dès que sa condition est remplie.

### Les deux modes

Le mode vient de la variable d'environnement `AUDIO_MODE`, lue dans `core/short_scene.py`. Ne JAMAIS y mettre `"prod"` par défaut, ni l'enregistrer dans `.env`, un script ou la configuration d'un environnement.

- **`dev`, par défaut** : `GTTSService(lang="fr")`, 0 crédit, accéléré de 23 % pour avoir le même débit que la voix « prof ». À la fin de chaque rendu dev, le terminal affiche le nombre de caractères qui seraient facturés en prod.
- **`prod`** : ElevenLabs, payant. Seulement une fois le script ET la mise en page validés, et le feu vert donné :

```bash
AUDIO_MODE=prod manim -c config/manim_prod.cfg episodes/<ep>/scene.py <SceneName>
```

Avant chaque appel payant, le terminal affiche le nombre de caractères absents du cache. Un appel en échec n'est jamais relancé automatiquement : s'arrêter et prévenir l'utilisateur.

### Identité vocale verrouillée

Constantes dans `core/short_scene.py`, à ne pas modifier sans demande explicite : en changer une seule fait refacturer toute la voix.

| Constante | Valeur |
|---|---|
| `ELEVENLABS_VOICE_ID` | `v4MWqmSgTVvXDLvVS3s7` (voix « prof ») |
| `ELEVENLABS_MODEL_ID` | `eleven_v4` |
| `ELEVENLABS_VOICE_SETTINGS` | `stability = 0.50`, `similarity_boost = 0.75`, `speed = 1.0` |

- `eleven_v4` ne gère que la stabilité et la similarité : la vitesse reste à `1.0`.
- `eleven_v4` n'accepte pas les balises SSML (`<break>`…) : créer les pauses avec la ponctuation, par exemple `…`.
- La voix passe par `ElevenLabsV4Service` (`core/elevenlabs_v4.py`), jamais par `ElevenLabsService` de `manim-voiceover`, incompatible avec le SDK actuel.
- Clé `ELEVEN_API_KEY` dans `.env`. En session cloud, le proxy ajoute la vraie clé : mettre une valeur factice devant la commande, `ELEVEN_API_KEY=proxy AUDIO_MODE=prod manim …`.

### Prononciation : vérifier chaque mot à risque

Claude n'entend pas la voix. Sur l'épisode 3, deux rendus finaux sont partis avec des mots mal dits. Trois leçons :

- **La voix gratuite ne prédit pas la vraie** : `emme` sonnait juste avec gTTS, et « amme » avec ElevenLabs.
- **La même écriture change d'une phrase à l'autre** : « LLM » était fluide dans deux passages et haché dans deux autres. Vérifier chaque occurrence, pas une seule.
- **Avoir les bons sons ne suffit pas** : ils doivent aussi s'enchaîner, sans silence au milieu du mot.

**Écritures connues**

| Mot | Écrire | Ne pas écrire |
|---|---|---|
| « tous » seul (« touSS ») ; devant un nom, il reste « tou » | `tous{tousse}` | |
| « plus » d'une addition ou d'une quantité | `plus{plusse}` | |
| « sens » | `sens{sanse}` | |
| « fils », « os » | selon le sens (« fiSS » ou « fil », « oSS » ou « o ») : à vérifier à chaque fois | |
| lettre n | `n` seul : `self.say` le lit `ènne` | |
| points et vecteurs | `AB{a-bé}`, `BC{bé-cé}`, `AC{a-cé}`, `N{ènne}` | `M{emme}` : « amme », comme dans « femme » |
| LLM, et tout sigle courant | `LLM` tel quel, dit d'un seul souffle | des tirets entre les lettres : ils hachent le sigle |
| ChatGPT | `ChatGPT{chatte-gé-pé-té}` | `tchatte…` : on entend un « t » |
| Gemini | `Gemini{gémini}` | |
| lettre x | `x{ixe}` : la liaison se fait seule (« deux‿ixe », « trois‿ixe ») | |

Ajouter ici chaque nouveau mot, une fois jugé bon à l'écoute.

**Méthode**

1. **Avec le script**, donner à l'utilisateur la liste des mots à risque et la prononciation prévue. Il corrige avant de payer.
2. **Payer d'abord les passages à risque**, un par un, et les mesurer avant de payer le reste. `ACTES=2 AUDIO_MODE=prod manim …` ne génère que la voix de la partie 2 : mettre d'abord le beat le plus risqué seul dans sa partie.
3. **Vérifier** avec `python scripts/prononciation.py episodes/<ep> --extrait`. Il n'appelle pas ElevenLabs. Lire les sons entendus de tous les beats, pas seulement les alertes : le script ne mesure que les sigles, les « ch » et les « r » roulés. Il n'écrit jamais le « s » de « plusse », même bien dit. En cas de doute, `--avis 11 15` demande un second avis gratuit sur ces beats : sur l'épisode 5, il a innocenté « te manque », entendu « de manque ».
4. **Réparer** : si une autre prise du même mot est réussie, la monter gratuitement, en coupant dans les silences (modèle : `episodes/ep03_llm/montage_voix.py`). Sinon, changer l'écriture et demander l'accord pour ce passage seulement.
5. **Faire écouter** à l'utilisateur l'extrait `media/export/<ep>_mots_a_ecouter.mp3`, avant le rendu final. S'il a déjà donné son feu vert pour la suite et que toutes les mesures sont bonnes, continuer sans attendre et joindre l'extrait à la livraison.

### Cache de la voix : ne JAMAIS le supprimer

- `media/voiceovers/` contient l'audio déjà payé. Une phrase en cache n'est jamais refacturée ; modifier un seul caractère d'un `audio_text` la refacture.
- Un fichier `<nom>_montage.wav` à côté d'un MP3 payé le remplace au rendu : c'est une retouche gratuite, l'original ne change pas. Relancer le script de montage si le dossier a été restauré.
- Ne jamais lancer `rm -r media`, `git clean -x` ou `git clean -X`. Pour faire de la place, supprimer seulement `media/videos/`, `media/images/`, `media/Tex/` et `media/texts/`.
- Ce dossier est ignoré par git. En session cloud, il disparaît donc avec la machine : après un rendu prod, prévenir l'utilisateur pour qu'il puisse récupérer l'audio payé.
- Les sous-titres `.srt` reprennent `audio_text`. `self.say` y remet `n` à la place de `ènne` ; pour toute autre écriture phonétique, passer la version lisible : `self.voiceover(text=audio_text, subcaption="…")`.

---

## 5. Workflow obligatoire pour chaque épisode

1. **Script.** Écrire le script découpé en beats (voix et tableau visuel/SFX), le mesurer avec `controle.py --script`, y joindre la liste des mots à risque avec leur prononciation, et **attendre la validation utilisateur** avant de coder. Avec `/video`, la proposition se fait d'abord dans la conversation et `script.md` est créé après validation.
2. **Code.** Découper la scène en méthodes propres (`beat_01_...`, `beat_02_...`).
3. **Contrôle automatique.** `python scripts/controle.py episodes/<ep>` lance le rendu dev gratuit (`SHOW_SAFE_ZONE = True`), puis signale : durée de plus de 2 minutes, `HORS SAFE ZONE`, `CHEVAUCHEMENT`, `RETARD` sur la voix, moments figés, écart entre le code et `script.md`. Il rejoue aussi l'épisode avec une voix 20 % plus rapide. Corriger et relancer jusqu'à « Aucun défaut détecté ».
4. **Contrôle visuel.** Le script crée dans `debug_frames/` des planches de toute la vidéo, à 2 images par seconde. Les **ouvrir et les regarder toutes**, surtout les passages d'un beat à l'autre : objet qui reste, qui clignote ou qui disparaît, écran vide, textes superposés. Le contrôle automatique ne voit pas ces défauts.
5. **Validation de l'utilisateur** sur la vidéo dev, avec la liste de ce qui a été corrigé et le nombre de caractères à facturer. Puis **attendre son feu vert explicite**.
6. **Vraie voix, d'abord en petit.** Après le feu vert, passer `SHOW_SAFE_ZONE = False` et générer la voix avec la config dev, plus rapide, en commençant par les parties qui contiennent des mots à risque (`ACTES=…`) :

```bash
AUDIO_MODE=prod manim -c config/manim_dev.cfg episodes/<ep>/scene.py <SceneName>
```

   Copier aussitôt la voix payée hors de `media/`. Puis `python scripts/controle.py episodes/<ep> --vraie-voix`, qui relit la voix en cache sans pouvoir rien facturer. Vérifier la durée, les retards et les respirations. Enfin, `python scripts/prononciation.py episodes/<ep> --extrait` : **pas de rendu final tant qu'un mot est mal dit** (méthode au bloc 4).
7. **Rendu final.** La voix est en cache : lancer sans clé, pour qu'aucun appel payant ne soit possible.

```bash
ELEVEN_API_KEY= AUDIO_MODE=prod manim -c config/manim_prod.cfg episodes/<ep>/scene.py <SceneName>
```

8. **Export.** `python scripts/export_final.py episodes/<ep>` règle le volume à -14 LUFS et prépare la vidéo, les sous-titres et l'archive de la voix. Remettre les trois à l'utilisateur, avec l'extrait des mots à risque et leur instant dans la vidéo. Dire ce qui a été mesuré, et ce que seule son oreille peut juger : l'intonation et le naturel.
9. **Description à publier**, dans la même livraison. Ton sobre : la question de l'accroche, puis une phrase sur ce que montre la vidéo, sans donner la réponse. Pas d'emoji ni de « abonne-toi ». Deux versions à copier :
   - TikTok et Instagram : 5 hashtags (maximum d'Instagram, et de TikTok d'après la presse spécialisée) ;
   - YouTube Shorts : un titre, et 15 hashtags au plus.

---

## Installation

Dépendances système sous Debian/Ubuntu (autres systèmes : [documentation Manim](https://docs.manim.community/en/stable/installation.html)) :

```bash
sudo apt-get install -y --no-install-recommends build-essential pkg-config libcairo2-dev libpango1.0-dev ffmpeg sox libsox-fmt-mp3 texlive-latex-extra texlive-fonts-recommended dvisvgm fonts-inter
```

Dépendances Python (3.11 ou plus) :

```bash
pip install -r requirements.txt
```

Outil de vérification de la prononciation, à installer sur chaque nouvelle machine avant de générer la vraie voix (il télécharge ensuite un modèle de 380 Mo) :

```bash
pip install -r requirements-prononciation.txt
```

Clé ElevenLabs, pour le mode prod en local : copier `.env.example` en `.env` et y mettre la clé. Ne jamais commiter `.env`.
