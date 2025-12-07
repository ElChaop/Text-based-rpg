from __future__ import annotations
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass
class Item:
    name: str
    description: str = ""
    item_type: str = "misc"  # "weapon", "armor", "potion", "misc"
    value: int = 0           # damage for weapons, defense for armor, heal for potions

    def __post_init__(self) -> None:
        self.name = self.name.upper()
        self.item_type = self.item_type.lower()

    def short(self) -> str:
        if self.item_type == "weapon":
            return f"{self.name} (WPN dmg:{self.value})"
        if self.item_type == "armor":
            return f"{self.name} (ARM def:{self.value})"
        if self.item_type == "potion":
            return f"{self.name} (POT heal:{self.value})"
        return self.name

    def long(self) -> str:
        base = f"{self.name}: {self.description}"
        if self.item_type == "weapon":
            base += f" — Weapon (damage {self.value})"
        elif self.item_type == "armor":
            base += f" — Armor (defense {self.value})"
        elif self.item_type == "potion":
            base += f" — Potion (heals {self.value})"
        return base
@dataclass
class Enemy:
    name: str
    max_hp: int
    attack: int
    defense: int
    description: str = ""
    loot_table: List[Tuple[Item, float]] = field(default_factory=list)

    hp: int = field(init=False)
    stunned: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.name = self.name.upper()
        self.hp = self.max_hp

    def is_alive(self) -> bool:
        return self.hp > 0

    def summary(self) -> str:
        return f"{self.name} (HP:{self.hp}/{self.max_hp} ATK:{self.attack} DEF:{self.defense})"


@dataclass
class Room:
    name: str
    description: str
    x: int
    y: int
    items: List[Item] = field(default_factory=list)
    enemy: Optional[Enemy] = None
    visited: bool = False

    def display(self) -> None:
        print("\n" + "=" * 40)
        print(f"You are in: {self.name}")
        if not self.visited:
            print(self.description)
            self.visited = True
        print(f"Position: ({self.x}, {self.y})")

        if self.items:
            print("Items in the room:")
            for it in self.items:
                print(f"  - {it.short()}")
        else:
            print("No items here.")

        if self.enemy and self.enemy.is_alive():
            print("Something hostile is here:", self.enemy.summary())
        else:
            print("No enemies in sight.")
        print("=" * 40)

from dataclasses import dataclass, field
from typing import List, Tuple, Optional

@dataclass
class Item:
    name: str
    description: str = ""
    item_type: str = "misc"  # e.g., "weapon", "armor", "potion", "misc"
    value: int = 0           # damage, defense, healing, or value

    def __post_init__(self) -> None:
        self.name = self.name.upper()
        self.item_type = self.item_type.lower()

    # ... (Item methods omitted for brevity)

@dataclass
class Enemy:
    name: str
    max_hp: int
    attack: int
    defense: int
    description: str = ""
    loot_table: List[Tuple[Item, float]] = field(default_factory=list)  # (Item, drop chance)

    hp: int = field(init=False)
    stunned: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.name = self.name.upper()
        self.hp = self.max_hp

    def is_alive(self) -> bool:
        return self.hp > 0

    def summary(self) -> str:
        return f"{self.name} (HP:{self.hp}/{self.max_hp} ATK:{self.attack} DEF:{self.defense})"
