from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import RED

from PyQt5.QtCore import QRectF

class RescueCenter(ModifiableRectangle, DefaultEntity):
    MAX = 1
    def __init__(self, x, y, w, h):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        super().__init__(QRectF(x, y, w, h), RED, border=True)

    def is_rescue_center(self):
        return True
    
    def get_dict(self): 
        return {
            'x': int(self.x()),
            'y': int(self.y()),
            'width': int(self.width()),
            'height': int(self.height())
        }
