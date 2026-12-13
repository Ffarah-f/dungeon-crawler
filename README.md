# Dungeon Crawler

Projet Python (POO + design patterns) : un jeu de combat au tour par tour.
On choisit un héros (mage/guerrier) et on doit survivre à 8 vagues de monstres.
La vague 4 est le Roi Gobelin et la dernière est le Roi Slime(boss fights).
Entre les vagues il y a une boutique pour acheter des potions, de l'armure ou des enchantements pour son arme.

Le jeu existe en deux versions qui utilisent le même code de jeu (le dossier `jeu/`) :
- une version **terminal** : on tape le numéro de l'action ;
- une version **graphique** avec pygame, avec nos sprites en pixel art faits sur Piskel.

## Installation et lancement

```
pip install -r requirements.txt
python main.py              # version terminal
python main_graphique.py    # version graphique
python -m pytest            # les tests 
```

## Comment jouer

À chaque tour on a 4 actions :
1. **Attaquer** la cible choisie
2. **Capacité spéciale** : Boule de feu pour le mage (gros dégâts sur une cible, ignore la défense),
   Tourbillon pour le guerrier (touche tous les monstres). Elle se recharge en 3 tours.
3. **Boire une potion** (+12 PV)
4. **Se défendre** : on prend 2 fois moins de dégâts ce tour-ci

Ensuite c'est au tour des monstres. Dans la version graphique on joue avec les touches 1 à 4 ou la souris,
et on change de cible avec les flèches gauche/droite ou en cliquant sur un monstre.

Chaque monstre tué donne de l'or. Après chaque vague on récupère 30 % de ses PV et on passe à la boutique :
potion (10 or), enchantement de feu +2 dégâts (30 or), affûtage +15 % de critique (20 or),
givre qui peut étourdir (25 or) et armure +1 défense (25 or). Les enchantements se cumulent.

Les monstres :
- Slime rouge et Gobelin : attaquent à chaque tour
- Chauve-souris : rate souvent mais tape plus fort quand elle touche
- Squelette : plus de PV et 1 de défense
- Roi Gobelin : tous les 3 tours il prépare un coup qui fait x2 (c'est le moment de se défendre), et il s'énerve sous la moitié de ses PV
- Roi Slime (boss final) : pareil que le roi govlin, et en plus il peut empoisonner

Il y a 3 difficultés dans les paramètres; facile, normal ou difficile.

## Architecture du projet

```
main.py                 lance la version terminal
main_graphique.py       lance la version graphique
jeu/
  arena.py              la partie : vagues, tours, boutique
  characters.py         Character, Hero, Monster
  factories.py          création des héros et des monstres
  waves.py              construction des vagues
  weapons.py            armes et enchantements
  strategies.py         comportement des monstres
  commands.py           actions du joueur
  conditions.py         états (normal, empoisonné, étourdi)
  events.py             bus d'évènements, journal, or, score
  specials.py           boule de feu et tourbillon
  config.py             réglages (vagues, boutique, difficultés)
  console.py            version terminal (écrans du jeu)
graphique/
  app.py                boucle pygame
  screens.py            écrans (menu, combat, boutique, fin)
  effects.py            animations du combat
  sprites.py            chargement des images
  config.py             taille de la fenêtre, couleurs
tests/                  tests pytest 
```


## Design patterns utilisés

**Création**
- **Factory Method** (`factories.py`) : `HeroFactory` et `MonsterFactory` ont une méthode `create_hero()` / `create_monster()` redéfinie dans chaque sous-classe (les factoriess). Pour ajouter un monstre il suffit d'ajouter une fabrique.
- **Builder** (`waves.py`) : une vague se construit en plusieurs étapes (numéro, monstres, description, numérotation des monstres en horde). `WaveBuilder` fait les étapes et `WaveDirector` connaît la composition de chaque vague.

**Structure**
- **Decorator** (`weapons.py`) : les enchantements achetés sont rajouter a l'arme et ajoutent leur effet. On peut les cumuler dans n'importe quel ordre sans faire une classe pour chaque combinaison.

**Comportement**
- **Strategy** (`strategies.py`) : chaque monstre a un objet stratégie qui décide ce qu'il fait à son tour. `Crushing` utilise une autre stratégie à l'intérieur (le Roi Slime est Crushing + Venomous).
- **Command** (`commands.py`) : chaque action du joueur est un objet avec `execute(arena)`. Le terminal et la version graphique créent les mêmes commandes, et on peut tester les combats sans clavier.
- **State** (`conditions.py` et les écrans) : l'état d'un personnage décide lui-même ce qui se passe au début du tour et quand il s'arrête. Les écrans du jeu (menu, combat, boutique, fin) marchent pareil : chaque écran choisit l'écran suivant(c'est dans la methode).
- **Observer** (`events.py`, `graphique/effects.py`) : la partie publie des évènements et le journal, l'or, le score et les animations de la version graphique s'abonnent. C'est grâce à ça qu'on a pu ajouter la version graphique sans changer la logique du jeu.

## Tests

`python -m pytest` lance les tests, à peu près un fichier par pattern plus les règles du combat : fabriques, vagues, enchantements, comportements des monstres,
actions, déroulement d'une partie, écrans du terminal, et la version graphique.

## Pixel art

Tous les personnages ont été dessinés sur Piskel (les fichiers sont dans `assets`, on peut les ouvrir
sur piskelapp.com) puis exportés en png dans `assets/sprites/`, c'est ces png que le jeu charge.
