ENEMY_CATALOG = {
    'rat': {
        'description': 'A small animal.',
        'hp': 8,
        'attack': 2,
        'defense': 0,
        'loot': []
    },
    'goblin': {
      'description': "No idea what a goblin is.",
      'hp': 15,
      'attack': 4,
      'defense': 1  ,
      'loot': ["healing potion"]
    }
}

class Enemy:
    def __init__(self, name, description, hp, attack, defense, loot) -> None:
        """Initialize an enemy with name, description, hp, attack, defense and loot"""
        self.name = name
        self.description = description
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.loot = list(loot)
        
    def is_alive(self) -> bool:
        """Returns bool. Whether the enemy is alive or not"""
        while self.hp > 0:
            return True
        return False
    
    def take_damage(self, amount) -> int:
        """Returns the damage taken"""
        if amount > self.hp:
            amount = self.hp
            self.hp -= amount
            return amount
        self.hp -= amount
        return amount
        
    
    def __str__(self) -> str:
        return f"{self.name}"
    

def create_enemy(name) -> Enemy | None:
    """Creates an enemy object is the name is in enemy catalog"""
    if name is None:
        return None
    name = name.lower().strip()
    enemy = ENEMY_CATALOG.get(name)
    if enemy is not None:
        return Enemy(name, **enemy)
    return None

