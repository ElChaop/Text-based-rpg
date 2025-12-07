# room.py
from typing import List, Optional
from item import Item
from models import Enemy

class Room:
    def __init__(self, name: str, description: str, pos_x: int, pos_y: int) -> None:
        self.name = name
        self.description = description
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.visited = False
        self.items: List[Item] = []
        self.enemy: Optional[Enemy] = None

    def display(self) -> None:
        print(f"\n{self.name}")
        if not self.visited:
            print(self.description)
            self.visited = True

        print(f"ROOM POSITION: X={self.pos_x}, Y={self.pos_y}")

        if self.items:
            print("ITEMS HERE:")
            for item in self.items:
                print(f" - {item.short_description()}")
        else:
            print("No items in this room.")

        if self.enemy and self.enemy.is_alive():
            print("An enemy is here:", self.enemy.summary())
