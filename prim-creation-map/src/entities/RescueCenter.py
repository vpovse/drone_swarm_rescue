from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import RED

from PyQt5.QtCore import QRectF

class RescueCenter(ModifiableRectangle, DefaultEntity):
    MAX = 1
    def __init__(self, x, y, w, h):
        super().__init__(QRectF(x, y, w, h), RED)

    def is_rescue_center(self):
        return True
    
    def get_dict(self):
        return {
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.height()
        }