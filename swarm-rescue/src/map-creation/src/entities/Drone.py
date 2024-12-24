from entities.DefaultEntity import DefaultEntity
from shapes.Picture import ModifiablePicture

class Drone(ModifiablePicture, DefaultEntity):
    MAX = 10
    def __init__(self, x, y):
        x = int(x)
        y = int(y)
        super().__init__("images/drone_v2.png", x, y)

    def is_drone(self):
        return True
    
    def get_dict(self):
        return {
            "x": int(self.x()),
            "y": int(self.y()),
            "a": 0,
            "height" : 0,
            "width" : 0
        }
