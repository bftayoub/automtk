# Chaîne TikTok / Reels / Shorts : vulgarisation scientifique (maths, IA, physique)

Vidéos verticales 9:16 en Manim Community et ElevenLabs. Ces règles sont permanentes et s'appliquent à chaque épisode. Pour en lancer un : `/video <sujet>`.

## Repères du projet

| Chemin | Rôle |
|---|---|
| `core/theme.py` | Palette, positions fixes, `Badge`, `card`, `label`, `equation`, `fit_safe` |
| `core/short_scene.py` | `ShortScene` : mode audio, identité vocale, SFX, safe zone |
| `core/elevenlabs_v4.py` | `ElevenLabsV4Service` : appel payant et cache de la voix |
| `core/sync.py` | `SpeechClock` : retrouve l'instant où chaque mot est prononcé ; `WithPauses` : respirations |
| `config/manim_dev.cfg`, `config/manim_prod.cfg` | Rendus 540×960 à 30 fps et 1080×1920 à 60 fps |
| `assets/sfx/` | SFX, régénérables avec `python scripts/generate_sfx.py` |
| `episodes/epXX_<nom>/` | `script.md`, `scene.py`, `debug_frames/` (non commité) |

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

Avant d'écrire tout nouveau script, relire `episodes/ep01_recurrence/script.md` comme modèle de référence (étalon de clarté, de rythme, de séparation des 4 actes et d'accessibilité).

### Structure obligatoire en 4 actes étanches (ne jamais mélanger les couches)

1. **Acte 1 — Hook et mystère concret.** Accroche immédiate dès la 1re seconde, jamais de « Bonjour à tous ». Exemple visuel ultra-simple, sans aucun jargon.
2. **Acte 2 — Analogie intuitive pure.** Une image du quotidien qui fait comprendre l'idée globale, sans aucune lettre mathématique ni formule.
3. **Acte 3 — Traduction en règle mathématique générale.** Énoncer clairement ce que l'analogie signifie *en général* en maths, avant de revenir à l'exemple. Désamorcer explicitement le blocage mental classique des élèves sur ce concept.
4. **Acte 4 — Application pas à pas sur l'exemple, puis conclusion.** Montrer le pont exact entre le visuel et la formule, puis conclure par une image mémorable (par exemple un split-screen des cas d'échec ou une boucle finale).

### Règles d'écriture

- **Concret avant le jargon** : on montre l'action visuellement *avant* de prononcer le mot savant.
- **Oral 100 % humain, formalisme à l'écran** : ne jamais dicter de notations intimidantes (« pour tout n appartenant à N », « P de n »…). L'oral reste conversationnel pendant que les notations propres s'affichent.
- **Préparation silencieuse** : tout ingrédient mathématique utilisé dans la preuve finale (par exemple `2n+1`) est visuellement semé dès l'exemple de l'Acte 1. Rien ne sort de nulle part.
- **Formatage ElevenLabs** : dans `audio_text`, écrire tous les nombres et toutes les formules en toutes lettres (par exemple `deux ènne plus un` si la lettre isolée `n` pose souci à la prononciation). Phrases courtes et bien ponctuées.

### Auto-critique obligatoire « œil d'élève en difficulté »

Avant de soumettre un script, relis chaque phrase en te mettant strictement à la place d'un élève ou d'un spectateur qui a des difficultés en maths. Vérifie impérativement :

1. Aucun saut logique ni mélange entre une métaphore et un calcul dans la même phrase.
2. La règle mathématique générale est toujours expliquée simplement *avant* de l'appliquer à un exemple chiffré.
3. Chaque blocage mental classique des élèves est nommé et démonté explicitement.
4. Tout ingrédient qui apparaît dans une preuve finale a été semé visuellement dès l'exemple du début.
5. Zéro jargon ou notation intimidante prononcée à l'oral avant d'avoir été vue à l'écran.

Si une seule phrase peut perdre un débutant, réécris-la avant de me présenter le script.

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
- À la sortie du bloc, Manim attend en silence la fin de la voix. Si cette attente figée dépasse 0.4 s, ajouter une animation ou découper le beat.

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
        titre = Badge("Le mystère", color=AMBER).move_to(TITLE_POS)
        carre = Square(color=CYAN).move_to(STAGE_POS)
        with self.say("Un titre apparaît, puis un carré de côté n."):
            self.sfx("pop")
            self.play(FadeIn(titre, scale=0.8), run_time=0.4, rate_func=EASE_OUT)
            self.until("un carré", lead=0.1)  # attend que la voix arrive à ces mots
            self.play(Create(carre), run_time=self.rt_to("de côté"))
```

### Caler l'image sur la voix

- `self.say(texte)` : comme `voiceover`, mais un `n` isolé est lu `ènne` tandis que les sous-titres gardent `n`.
- `self.until("mots", lead=0.1)` : attend que la voix atteigne ces mots. Les repères se suivent dans l'ordre du texte. Fonctionne avec gTTS comme avec ElevenLabs, sans régler les temps à la main. Un `RETARD` dans le terminal signale des animations trop longues pour la phrase.
- `self.rt_to("mots", part)` : `run_time` qui remplit cette part du temps restant avant ces mots, borné entre 0.4 et 1.2 s.
- `self.add_ambience()`, au début de `construct` : fond très discret qui dérive, pour que l'image ne soit jamais figée.
- `self.exits(*a_garder)` : animations de sortie de tout l'écran, à combiner avec les entrées suivantes pour éviter un écran vide.
- Un arrêt plus marqué suit automatiquement chaque question (0,8 s) et chaque longue phrase (0,65 s à partir de 45 caractères). Il est ajouté dans une copie de l'audio : le régler dans `core/sync.py` ne refacture rien.
- Faire apparaître un mot savant ou une notation à l'écran juste avant qu'il soit prononcé (`lead` de 0.2 à 0.4 s).

### SFX

`self.sfx("pop")`, avec `time_offset` et `gain` en option. Fichier absent : un avertissement, puis le rendu continue sans ce son.

Sons disponibles : `whoosh_soft` et `swish` (déplacements), `pop` (apparition), `tick` (comptage), `clack` (pièce posée), `thud` (chute, échec), `lock_click` (verrouillage, preuve), `chime_warm` (déclic, réussite).

---

## 4. Gestion audio et économie de crédits ElevenLabs

> **RÈGLE IMPÉRATIVE. Tu as strictement interdiction de lancer un rendu avec `AUDIO_MODE=prod` ou d'appeler l'API ElevenLabs sans mon feu vert explicite dans le chat.** Tous tes tests, rendus dev et extractions `debug_frames/` doivent tourner exclusivement en mode `dev` (gTTS).
>
> Un feu vert vaut pour le rendu demandé, pas pour les suivants. Valider un script ou une mise en page n'est pas un feu vert pour la prod.

### Les deux modes

Le mode vient de la variable d'environnement `AUDIO_MODE`, lue dans `core/short_scene.py`. Ne JAMAIS y mettre `"prod"` par défaut, ni l'enregistrer dans `.env`, un script ou la configuration d'un environnement.

- **`dev`, par défaut** : `GTTSService(lang="fr")`, 0 crédit, accéléré de 28 % pour avoir le même débit que la voix « prof ». À la fin de chaque rendu dev, le terminal affiche le nombre de caractères qui seraient facturés en prod.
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

### Cache de la voix : ne JAMAIS le supprimer

- `media/voiceovers/` contient l'audio déjà payé. Une phrase en cache n'est jamais refacturée ; modifier un seul caractère d'un `audio_text` la refacture.
- Ne jamais lancer `rm -r media`, `git clean -x` ou `git clean -X`. Pour faire de la place, supprimer seulement `media/videos/`, `media/images/`, `media/Tex/` et `media/texts/`.
- Ce dossier est ignoré par git. En session cloud, il disparaît donc avec la machine : après un rendu prod, prévenir l'utilisateur pour qu'il puisse récupérer l'audio payé.
- Les sous-titres `.srt` reprennent `audio_text`. `self.say` y remet `n` à la place de `ènne` ; pour toute autre écriture phonétique, passer la version lisible : `self.voiceover(text=audio_text, subcaption="…")`.

---

## 5. Workflow obligatoire pour chaque épisode

1. **Script.** Écrire le script découpé en beats (voix et tableau visuel/SFX) dans `episodes/epXX_<nom>/script.md` et **attendre la validation utilisateur** avant de coder. Avec `/video`, la proposition se fait d'abord dans la conversation et `script.md` est créé après validation.
2. **Code.** Découper la scène en méthodes propres (`beat_01_...`, `beat_02_...`).
3. **Rendu dev.** `config/manim_dev.cfg`, `SHOW_SAFE_ZONE = True`, sans définir `AUDIO_MODE` (donc `dev`). `ShortScene` signale dans le terminal les textes `HORS SAFE ZONE` et les `CHEVAUCHEMENT` après chaque animation.
4. **Contrôle visuel.** Extraire automatiquement 8 à 12 frames clés dans `episodes/epXX_<nom>/debug_frames/`, les **ouvrir et les inspecter une par une**, et corriger immédiatement tout débordement ou chevauchement. Les avertissements du terminal ne remplacent pas ce contrôle : ils ne voient ni les dessins ni ce qui se passe pendant une animation.
5. **Rendu final.** Seulement après validation visuelle **et feu vert explicite de l'utilisateur dans le chat**, passer `SHOW_SAFE_ZONE = False`, puis lancer le rendu 1080×1920 à 60 fps avec `AUDIO_MODE=prod`.

Extraction de 12 images réparties sur toute la vidéo (adapter les deux premières lignes à l'épisode) :

```bash
EP=episodes/ep01_nom
VIDEO=media/videos/scene/960p30/NomEpisode.mp4
mkdir -p "$EP/debug_frames" && rm -f "$EP"/debug_frames/frame_*.png
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO")
ffmpeg -v error -i "$VIDEO" -vf "fps=12/$D" -frames:v 12 "$EP/debug_frames/frame_%02d.png"
```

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

Clé ElevenLabs, pour le mode prod en local : copier `.env.example` en `.env` et y mettre la clé. Ne jamais commiter `.env`.
