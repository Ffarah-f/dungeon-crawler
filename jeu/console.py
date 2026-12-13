import random
from abc import ABC, abstractmethod
from .commands import AttackCommand, DefendCommand, PotionCommand, SpecialCommand
from .config import DIFFICULTIES, NB_WAVES, SHOP
from .factories import HERO_FACTORIES
from .arena import Arena

BANNER = r"""
 ==================================================
           D U N G E O N   C R A W L E R
     survivez à 8 vagues et battez le Roi Slime
      pour finir la partie
 ==================================================
"""
LINE = "-" * 50

class Screen(ABC):
    def __init__(self, console):
        self.console = console

    @abstractmethod
    def step(self): ...

class MenuScreen(Screen):
    def step(self):
        c = self.console
        c.show(BANNER)
        c.show(f"  Difficulté : {c.difficulty}")
        choice = c.menu(["Jouer", "Paramètres", "Quitter"])
        if choice == 1:
            c.change(NewHeroScreen(c))
        elif choice == 2:
            c.change(SettingsScreen(c))
        elif choice == 3:
            c.running = False

class SettingsScreen(Screen):
    def step(self):
        c = self.console
        names = list(DIFFICULTIES)
        c.show("\n=== Paramètres : difficulté ===")
        labels = []
        for n in names:
            d = DIFFICULTIES[n]
            text = f"{n} ({d['hp']:+} PV max, {d['gold']} or au depart"
            text += f", monstres +{d['monster_atk']} ATQ)" if d["monster_atk"] else ")"
            labels.append(text)
        choice = c.menu(labels + ["Retour"])
        if choice and choice <= len(names):
            c.difficulty = names[choice - 1]
            c.show(f"Difficulté : {c.difficulty}")
        c.change(MenuScreen(c))

class NewHeroScreen(Screen):
    def step(self):
        c = self.console
        name = c.ask("\nNom de votre héros : (optionnel)").strip() or "Brakk"
        c.show("Choisissez votre classe :")
        factories = list(HERO_FACTORIES.values())
        labels = []
        for f in factories:
            h = f.create_hero(name)
            labels.append(f"{f.title} : {f.description} (PV {h.max_hp}, ATQ {h.attack}, DEF {h.defense})")
        choice = c.menu(labels)
        if choice:
            arena = Arena(name, factories[choice - 1], c.difficulty, rng=c.rng)
            c.show(f"\n{arena.hero.name} le {arena.hero.title.lower()} entre dans le donjon...")
            c.change(CombatScreen(c, arena))

class CombatScreen(Screen):
    def __init__(self, console, arena):
        super().__init__(console)
        self.arena = arena

    def panel(self):
        a, h = self.arena, self.arena.hero
        lines = [LINE,
                 f" VAGUE {a.wave.number}/{NB_WAVES}",
                 f" {h.name} le {h.title.lower()}  {h.hp_bar()} {h.hp_text()}",
                 f"   ATQ {h.attack} DEF {h.defense}  Potions {h.potions}  Or {h.gold} Etat : {h.condition}",
                 " Ennemis :"]
        for m in a.wave.monsters:
            bar = m.hp_bar() if m.alive else " " * 12
            lines.append(f"   {bar} {m}")
        lines.append(LINE)
        return "\n".join(lines)

    def step(self):
        c, a, h = self.console, self.arena, self.arena.hero
        c.flush(a)
        c.show(self.panel())
        special = f"{h.special.name} ({'prête' if h.special_ready else f'dans {h.cooldown} tour(s)'})"
        choice = c.menu(["Attaquer", special, f"Boire une potion ({h.potions})", "Se défendre"],
                        prompt="Votre action : ")
        if choice is None:
            return
        if choice == 1:
            command = AttackCommand(self.pick_target())
        elif choice == 2:
            needs = h.special.needs_target and h.special_ready
            command = SpecialCommand(self.pick_target() if needs else 0)
        elif choice == 3:
            command = PotionCommand()
        else:
            command = DefendCommand()
        c.show("")
        a.play(command)
        c.flush(a)
        if a.phase == "shop":
            c.change(ShopScreen(c, a))
        elif a.finished:
            c.change(EndScreen(c, a))

    def pick_target(self):
        monsters = self.arena.monsters
        if len(monsters) == 1:
            return 0
        choice = self.console.menu([str(m) for m in monsters], prompt="Quelle cible ? ")
        return (choice or 1) - 1

class ShopScreen(Screen):
    def __init__(self, console, arena):
        super().__init__(console)
        self.arena = arena

    def step(self):
        c, a, h = self.console, self.arena, self.arena.hero
        c.show(f"\n=== Boutique === (Or : {h.gold} | Potions : {h.potions} | {h.hp_text()})")
        c.show(f"Votre arme : {h.weapon}")
        c.show(f"Prochaine vague : {a.wave.number + 1}/{NB_WAVES}")
        labels = [f"{label} - {price} or" for _, label, price in SHOP]
        choice = c.menu(labels + ["Combattre la vague suivante"])
        if choice is None:
            return
        if choice <= len(SHOP):
            a.buy(SHOP[choice - 1][0])
            c.flush(a)
        else:
            c.show("")
            a.next_wave()
            c.change(CombatScreen(c, a))

class EndScreen(Screen):
    def __init__(self, console, arena):
        super().__init__(console)
        self.arena = arena

    def step(self):
        c, a = self.console, self.arena
        title = "VICTOIRE !" if a.phase == "won" else "DEFAITE..."
        c.show(f"\n=== {title} ===")                                    #en cas de defaite
        c.show(f"Vague atteinte : {a.wave.number}/{NB_WAVES}")
        c.show(f"Monstres vaincus : {a.scores.kills}   Score : {a.scores.score}")
        c.show(f"Actions jouées : {len(a.history)}")
        c.ask("\nAppuyez sur Entrée pour revenir au menu...")
        c.change(MenuScreen(c))

class Console: 
    def __init__(self, input_fn=input, output_fn=print, rng=None):
        self.input_fn = input_fn
        self.output_fn = output_fn
        self.rng = rng or random.Random()
        self.difficulty = "normal"
        self.running = True
        self.screen = MenuScreen(self)

    def change(self, screen):
        self.screen = screen

    def show(self, text):
        self.output_fn(text)

    def ask(self, prompt):
        return self.input_fn(prompt)

    def flush(self, arena):
        for line in arena.journal.unread():
            self.show(line)

    def menu(self, labels, prompt="Votre choix : "):
        for i, label in enumerate(labels, 1):
            self.show(f"  {i}. {label}")
        answer = self.ask(prompt).strip()
        if answer.isdigit() and 1 <= int(answer) <= len(labels):
            return int(answer)
        self.show("Choix invalide.")
        return None

    def run(self):
        try:
            while self.running:
                self.screen.step()
        except (EOFError, KeyboardInterrupt):
            pass
        self.show("\nÀ bientôt !")
