from dataclasses import dataclass

@dataclass
class Item:
    name: str
    description: str
    type: str = "misc"
    value: int = 0

    def short_description(self) -> str:
        if self.type == "weapon":
            return f"{self.name.upper()} (WPN dmg:{self.value})"
        if self.type == "armor":
            return f"{self.name.upper()} (ARM def:{self.value})"
        if self.type == "potion":
            return f"{self.name.upper()} (POTION heal:{self.value})"
        return self.name.upper()