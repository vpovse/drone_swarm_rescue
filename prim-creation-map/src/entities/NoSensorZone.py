from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import GRAY_TRANS

from PyQt5.QtCore import QRectF

class NoSensorZone(ModifiableRectangle, DefaultEntity):
    MAX = 1 
    def __init__(self, x, y, w, h):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        super().__init__(QRectF(x, y, w, h), GRAY_TRANS)

    def is_no_sensor_zone(self):
        return True
    
    def get_dict(self): 
        return {
            'x': int(self.x()),
            'y': int(self.y()),
            'width': int(self.width()),
            'height': int(self.height())
        }
