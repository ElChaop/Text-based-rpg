import sys
from setup import create_game_world, create_player

def main():
    game = create_game_world()
    player = create_player()

    print("\nWelcome to the Adventure! Use W/A/S/D to move. Type Q to quit.\n")

    while True:
        game.enter_room(player)
        game.prompt_options(player)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGame interrupted. Goodbye!")
        sys.exit(0)
