
TITLE = "Dungeon Crawler"
SPRITE = 24
SCREEN_W, SCREEN_H = 960, 640
FPS = 30
ARENA_TOP, ARENA_BOTTOM = 48, 430   # zone de combat (le reste : boutons et journal)

# couleurs de l'interface
GOLD = (255, 210, 90)
TEXT = (235, 228, 215)
MUTED = (175, 160, 145)
CARD = (34, 23, 18)
CARD_ON = (56, 38, 28)
EDGE = (95, 70, 50)
RED = (200, 50, 50)
GREEN = (90, 190, 80)
BLUE = (120, 190, 255)

# nom du monstre (sans « #1 ») -> image
MONSTER_SPRITES = {
    "slime": "slime", "chauve-souris": "bat", "gobelin": "goblin", "squelette": "skeleton",
    "roi gobelin": "goblin_king", "roi slime": "slime_king",
}
