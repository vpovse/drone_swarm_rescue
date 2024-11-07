from entities.DefaultEntity import DefaultEntity
from shapes.Picture import ModifiablePicture

class Character(ModifiablePicture, DefaultEntity):
    MAX = 1000
    def __init__(self, x, y):
        super().__init__("images/character.png", x, y)

    def is_character(self):
        return True
    
    def get_dict(self):
        return {
            "x": self.x(),
            "y": self.y(),
            "path" : []
        }
