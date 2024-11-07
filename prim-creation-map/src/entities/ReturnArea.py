from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import BLUE

from PyQt5.QtCore import QRectF

class ReturnArea(ModifiableRectangle, DefaultEntity):
    MAX = 1
    def __init__(self, x, y, w, h):
        super().__init__(QRectF(x, y, w, h), BLUE)

    def is_return_area(self):
        return True
    
    def get_dict(self):
        return {
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.height()
        }