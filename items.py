
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent

ITEM_CATALOG = {
    "wooden sword":   {
        "kind": "weapon",
        "description": "A plain training sword.",
        "damage": 3,
    },
    "leather vest":   {
        "kind": "armor",
        "description": "A scurffed leather vest.",
        "defense": 1,
    },
    "healing potion":  {
        "kind": "consumable",
        "description": "A small red bottle.",
        "heal_amount": 20,
    },
    "rusty key":       {
        "kind": "key",
        "description": "A rusty iron key.",
        "unlocks": "cellar door",
    },
}

def load_item_catalog():
    pass

class Item:
    def __init__(self, name , description, alias=None) -> None:
        """Initialize an item with a name and description."""
        self.name = name
        self.description = description
        self.alias = alias
        
    def __str__(self) -> str:
        """Return the item's name."""
        return self.name
        
    def use(self, player):
        """Return the default response for using this item."""
        return f"You can't use the {self.name}."
    
    def equip(self, player):
        """Returns the default response for equiping items"""
        return f"You can't equip the {self.name}."
        
class Weapon(Item):
    def __init__(self, name, description, damage, alias=None) -> None:
        """Initialize a weapon with a damage value."""
        super().__init__(name, description, alias)
        self.damage = damage
    
    def use(self, player):
        """Return the default response for using this weapon."""
        return super().use(player)    
    def equip(self, player):
        old = player.unequip("weapon")
        for item in player.inventory:
            if self.name == str(item):
                player.weapon = item
                player.inventory.remove(item)
        return f"You equip the {self.name}."        
        
class Armor(Item):
    def __init__(self, name, description, defense, alias=None) -> None:
        """Initialize armor with a defense value."""
        super().__init__(name, description, alias)
        self.defense = defense
    
    def use(self, player):
        """Return the default response for using this armor."""
        return super().use(player)
    
    def equip(self, player):
        old = player.unequip("armor")
        for item in player.inventory:
            if self.name == str(item):
                player.armor = item
                player.inventory.remove(item)
        return f"You equip the {self.name}."  
          
class Consumable(Item):
    def __init__(self, name, description, heal_amount, alias=None) -> None:
        """Initialize a consumable with a healing amount."""
        super().__init__(name, description, alias)
        self.heal_amount = heal_amount
    
    def use(self, player):
        """Heal the player with this consumable and return a result message."""
        if player.hp == player.max_hp:
            return f"You are already at full health."
        
        healed = player.heal(self.heal_amount)
        remain = self.heal_amount - healed
        if remain <= 0:
            player.remove_item(self.name)
        self.heal_amount = remain 
        
        return f"You use the {self.name} and recover {healed} HP."
    def equip(self, player):
        return super().equip(player)

class Key(Item):
    def __init__(self, name, description, unlocks, alias=None) -> None:
        """Initialize a key with the lock or door it unlocks."""
        super().__init__(name, description, alias)
        self.unlocks = unlocks
        
    def use(self, player):
        """Return the key's response when used outside a lock."""
        return "There is nothing to unlock here."
    
    def equip(self, player):
        return super().equip(player)

KINDS = {
    'weapon': Weapon,
    'consumable': Consumable,
    'armor': Armor,
    'key': Key
}

def create_item(name: str | None) -> Item | None:
    """Creates an Item in the catalog"""
    name = _item_match(name)
    if not name or name not in ITEM_CATALOG or not isinstance(name, str):
        return None

    class_name = KINDS.get(ITEM_CATALOG[name]['kind'])
    description = ITEM_CATALOG[name]['description']
    extra = {}
    for key, value in ITEM_CATALOG[name].items():
        if key not in ['kind', 'description']:
            extra[key] = value
    if class_name:
        return class_name(name, description, **extra)


def _item_match(alias) -> str | None:
    """Return the catalog item name containing the said alias."""
    item_names, more_than = has_many_items(alias)
    
    if alias is None or not alias.strip() or more_than:
        if alias in item_names:
            return alias
        return None
    
    result = []
    alias = alias.strip().lower()
    for name in  ITEM_CATALOG: #first check the full name for exact match
        if alias == name:
            return name
        result.append(name)
    
    for name in result:
        for word in name.split():
            if alias == word:
                return name
    return alias

def has_many_items(alias):
    """Checks whether a said alias belongs to more that one item"""
    if alias is None or not alias.strip():
        return([], False)
    
    result = []
    name_ids = []
    alias = alias.lower().strip()
    for name_id in ITEM_CATALOG:
        if alias == name_id:
            result.append(name_id)
        name_ids.append(name_id)
            
    for name in name_ids:
        for word in name.split():
            if alias == word and name not in result:
                result.append(name)
                
    if len(result) <= 1:
        return (result, False)
    return (result, True)
