from models import Room, Enemy, Item
from player import Player
from game import Game

def create_game_world() -> Game:
    game = Game()

    # Create rooms (coordinates)
    start = Room("Starting Room", "A small stone chamber with a flickering torch on the wall.", 0, 0)
    armory = Room("Armory", "Racks of weapons and armor line the walls.", 1, 0)
    library = Room("Library", "Shelves filled with dusty books. You feel a faint magical hum.", 0, 1)
    dungeon = Room("Dungeon", "Cold, damp, and smells of decay.", 1, 1)

    # Items
    sword = Item("Sword", "A sharp steel blade.", "weapon", 7)
    shield = Item("Shield", "A sturdy wooden shield.", "armor", 5)
    potion = Item("Healing Potion", "A small vial that glows faintly.", "potion", 30)
    fire_staff = Item("Fire Staff", "A staff humming with warmth.", "weapon", 9)
    robe = Item("Mage Robe", "A robe that offers minor magical protection.", "armor", 3)

    # place items in rooms
    armory.items.extend([sword, shield, potion])
    library.items.extend([fire_staff, robe])

    # create enemies (prototypes)
    goblin = Enemy("Goblin", max_hp=50, attack=8, defense=2,
                   description="A small, sneaky creature.", loot_table=[(potion, 0.5)])
    skeleton = Enemy("Skeleton", max_hp=60, attack=10, defense=3,
                     description="A walking pile of bones.", loot_table=[])

    # Add enemies to random pool
    game.random_enemies.extend([goblin, skeleton])

    # add rooms to game map
    for r in (start, armory, library, dungeon):
        game.add_room(r)

    return game

def create_player() -> Player:
    player = Player()
    player.create_character()
    return player
