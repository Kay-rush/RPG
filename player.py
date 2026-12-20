class Player:
    def __init__(self) -> None:
        """Initialize a player with starting health and an empty inventory."""
        self.hp = 30
        self.max_hp = 30
        self.inventory = []
        self.base_attack = 2
        self.base_defense = 0
        self.weapon = None
        self.armor = None
        
    def add_item(self, item):
        """Add an item to the player's inventory."""
        self.inventory.append(item)
    
    def find_item(self, name):
        """Return the matching inventory item, or None when not found."""
        if name is not None:
            for item in self.inventory:
               if str(item) == name.lower().strip():
                    return item
        return None

    def has_item(self, name):
        """Return whether the named item is in the player's inventory."""
        if self.find_item(name):
            return True
        return False
    
    def remove_item(self, name):
        """Remove and return the matching inventory item, if present."""
        if self.find_item(name):
            removed = self.find_item(name)
            self.inventory.remove(removed) 
            return removed         
        return None

    def heal(self, amount):
        """Heal the player up to maximum health and return the amount healed."""
        healed = 0
        if self.hp < self.max_hp:
            need_healing = self.max_hp - self.hp
            if amount <= need_healing:
                self.hp += amount
                healed += amount
            else:
                self.hp += need_healing
                healed += need_healing
            
        return healed
        
    def describe_inventory(self):
        """Return a text description of the player's inventory."""
        if self.inventory:
            items = ", ".join([item.name for item in self.inventory])
            return f"You are carrying: {items}"
        return "You are not carrying anything."
    
    def attack_power(self):
        """Returns the attack power with or without a weapon."""
        if self.weapon is not None:
            return self.base_attack + self.weapon.damage
        return self.base_attack
    
    def defense_power(self):
        """Returns the defense power with or without a weapon."""
        if self.armor is not None:
            return self.base_defense + self.armor.defense
        return self.base_defense
    
    def take_damage(self, amount) -> int:
        """Returns the damage taken after an attack."""
        if amount > self.hp:
            amount = self.hp
            self.hp -= amount
            return amount
        self.hp -= amount
        return amount
    
    def is_alive(self) -> bool: 
        """Returns bool if player is alive."""
        while self.hp > 0:
            return True
        return False
    
    def unequip(self, slot):
        """Unequips weapon or armor if the equiped by the player."""
        if slot is None:
            return None
        if slot == 'weapon':
            if self.weapon:
                weapon = self.weapon
                self.inventory.append(self.weapon)
                self.weapon = None
                return weapon
            return None
        elif slot == 'armor':
            if self.armor:
                armor = self.armor
                self.inventory.append(self.armor)
                self.armor = None
                return armor
            return None     

    def describe_stats(self):
        """Returns the stats for the player."""
        stats = [
            f"HP: {self.hp}/{self.max_hp}", 
            f"Attack: {self.attack_power()}", 
            f"Defense: {self.defense_power()}", 
            f"Weapon: {self.weapon or 'none'}",
            f"Armor: {self.armor or 'none'}"
            ]
        return "\n".join(stats)
    
