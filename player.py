from typing import List, Optional
from models import Item, Room, Enemy
import random


class Player:
    def __init__(self) -> None:
        self.name: Optional[str] = None
        self.char_class: Optional[str] = None

        # position
        self.x: int = 0
        self.y: int = 0

        # base stats
        self.max_hp: int = 100
        self.hp: int = 100
        self.strength: int = 10
        self.dexterity: int = 10

        # equipment & inventory
        self.inventory: List[Item] = []
        self.equipped_weapon: Optional[Item] = None
        self.equipped_armor: Optional[Item] = None

        # combat flags
        self.ability_used: bool = False

    # ------ Display & utility ------

    def display_status(self) -> None:
        print("\n--- PLAYER STATUS ---")
        print(f"Name : {self.name or 'UNNAMED'}")
        print(f"Class: {self.char_class or 'None'}")
        print(f"HP   : {self.hp}/{self.max_hp}")
        print(f"STR  : {self.strength}    DEX: {self.dexterity}")
        print(f"Pos  : ({self.x}, {self.y})")
        print(f"Weapon: {(self.equipped_weapon.name if self.equipped_weapon else 'None')}")
        print(f"Armor : {(self.equipped_armor.name if self.equipped_armor else 'None')}")
        inv = ", ".join(it.short() for it in self.inventory) if self.inventory else "(empty)"
        print(f"Inventory: {inv}")
        print("----------------------\n")

    def roll(self, sides: int = 20) -> int:
        r = random.randint(1, sides)
        print(f"{self.name or 'PLAYER'} rolls a d{sides}: {r}")
        return r

    # ------ Character creation ------

    def create_character(self) -> None:
        print("=== Create your character ===")
        while not self.name:
            n = input("Enter your character's name: ").strip()
            if n:
                self.name = n
                print(f"Hello, {self.name}!")
        print("\nChoose a class:")
        print("1) Knight      — Strong, high HP, special: Shield Bash (stuns)")
        print("2) Mage        — High dexterity, special: Fireball (heavy damage)")
        print("3) Necromancer — Balanced, special: Drain Life (damage + heal)")

        while not self.char_class:
            choice = input("Enter 1, 2 or 3: ").strip()
            if choice == "1":
                self.char_class = "Knight"
                self.max_hp = 120
                self.hp = self.max_hp
                self.strength = 15
                self.dexterity = 8
            elif choice == "2":
                self.char_class = "Mage"
                self.max_hp = 80
                self.hp = self.max_hp
                self.strength = 8
                self.dexterity = 15
            elif choice == "3":
                self.char_class = "Necromancer"
                self.max_hp = 90
                self.hp = self.max_hp
                self.strength = 10
                self.dexterity = 12
            else:
                print("Invalid selection. Choose 1, 2 or 3.")
        print(f"You are now a {self.char_class}. Good luck, {self.name}!\n")

    # ------ Inventory & equipment ------

    def show_inventory(self) -> None:
        print("\n--- Inventory ---")
        if not self.inventory:
            print("(empty)")
        else:
            for i, it in enumerate(self.inventory, 1):
                print(f"{i}. {it.short()}")
        print("-----------------\n")

    def find_item_in_inventory(self, name_prefix: str) -> Optional[Item]:
        name_prefix = name_prefix.upper()
        for it in self.inventory:
            if it.name.startswith(name_prefix):
                return it
        return None

    def use_item(self, name: str) -> bool:
        it = self.find_item_in_inventory(name)
        if not it:
            print("You don't have that item.")
            return False

        if it.item_type == "potion":
            heal = it.value
            old = self.hp
            self.hp = min(self.max_hp, self.hp + heal)
            self.inventory.remove(it)
            print(f"You drink the {it.name} and recover {self.hp - old} HP. ({self.hp}/{self.max_hp})")
            return True

        if it.item_type in ("weapon", "armor"):
            print(f"To equip {it.name}, use the command: EQUIP {it.name}")
            return False

        print(f"You examine/use the {it.name}. {it.description or 'Nothing obvious happens.'}")
        return True

    def equip_item(self, name: str) -> bool:
        it = self.find_item_in_inventory(name)
        if not it:
            print("You don't have that item to equip.")
            return False
        if it.item_type == "weapon":
            self.equipped_weapon = it
            print(f"You equip {it.name} as your weapon.")
            return True
        if it.item_type == "armor":
            self.equipped_armor = it
            print(f"You equip {it.name} as your armor.")
            return True
        print("You can only equip weapons or armor.")
        return False

    def unequip(self, which: str) -> None:
        which = which.upper()
        if which == "WEAPON":
            if self.equipped_weapon:
                print(f"You unequip {self.equipped_weapon.name}.")
                self.equipped_weapon = None
            else:
                print("No weapon equipped.")
        elif which == "ARMOR":
            if self.equipped_armor:
                print(f"You unequip {self.equipped_armor.name}.")
                self.equipped_armor = None
            else:
                print("No armor equipped.")
        else:
            print("Specify UNEQUIP WEAPON or UNEQUIP ARMOR.")

    def take_item(self, room: Room, name: str) -> bool:
        target = None
        for it in room.items:
            if it.name.startswith(name.upper()):
                target = it
                break
        if not target:
            print("That item is not here.")
            return False
        self.inventory.append(target)
        room.items.remove(target)
        print(f"You picked up: {target.name}.")
        return True

    def drop_item(self, room: Room, name: str) -> bool:
        it = self.find_item_in_inventory(name)
        if not it:
            print("You don't have that item.")
            return False
        room.items.append(it)
        self.inventory.remove(it)
        print(f"You dropped: {it.name}.")
        if self.equipped_weapon == it:
            self.equipped_weapon = None
            print(f"You also unequipped {it.name}.")
        if self.equipped_armor == it:
            self.equipped_armor = None
            print(f"You also unequipped {it.name}.")
        return True

    # ------ Combat helpers ------

    def calculate_attack_damage(self) -> int:
        weapon_dmg = self.equipped_weapon.value if self.equipped_weapon else 0
        base = self.strength + weapon_dmg + random.randint(1, 10)
        return base

    def use_ability(self, enemy: Enemy) -> bool:
        if self.ability_used:
            print("You've already used your special ability this combat.")
            return False
        if not self.char_class:
            print("You have no class - no ability available.")
            return False

        print(f"{self.name} uses special ability ({self.char_class})!")
        if self.char_class == "Knight":
            weapon_val = self.equipped_weapon.value if self.equipped_weapon else 5
            damage = int((self.strength + weapon_val) * 1.5)
            enemy.hp -= damage
            enemy.stunned = True
            print(f"Shield Bash hits {enemy.name} for {damage} damage and stuns them!")
        elif self.char_class == "Mage":
            damage = 30 + self.dexterity
            enemy.hp -= damage
            print(f"Fireball scorches {enemy.name} for {damage} damage (ignores armor)!")
        elif self.char_class == "Necromancer":
            damage = 20 + self.strength
            enemy.hp -= damage
            heal = damage // 2
            old = self.hp
            self.hp = min(self.max_hp, self.hp + heal)
            print(f"Drain Life deals {damage} damage and heals you for {self.hp - old} HP!")
        else:
            print("Unknown class ability.")
            return False

        self.ability_used = True
        return True
