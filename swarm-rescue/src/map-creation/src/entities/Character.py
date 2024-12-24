from entities.DefaultEntity import DefaultEntity
from shapes.Picture import ModifiablePicture

class Character(ModifiablePicture, DefaultEntity):
    MAX = 1000
    def __init__(self, x, y):
        x = int(x)
        y = int(y)
        super().__init__("images/character.png", x, y)

    def is_character(self):
        return True
    
    def get_dict(self):
        return {
            "x": int(self.x()),
            "y": int(self.y()),
            "width" : 0,
            "height" : 0,
            "path" : []
        }
