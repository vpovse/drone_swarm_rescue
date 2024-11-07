from PyQt5.QtWidgets import QGraphicsPixmapItem, QGraphicsItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPen, QBrush, QPixmap



class ModifiablePicture(QGraphicsPixmapItem):
    def __init__(self, file_dest, x, y):
        super().__init__(QPixmap(file_dest))
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemSendsGeometryChanges)
        self.setPos(x, y)
        self.setAcceptHoverEvents(True)

    def hoverMoveEvent(self, event):
        """Handle the resizing cursor when hovering over the edges of the rectangle"""

        self.setCursor(Qt.SizeAllCursor)
        
        super().hoverMoveEvent(event)

    def mouseMoveEvent(self, event):
        """Resize or move the rectangle"""
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Reset the resizing state on mouse release"""
        super().mouseReleaseEvent(event)

        
    def setDest(self, x, y):
        self.setPos(x, y)

    def x(self):
        return self.pos().x()

    def y(self):
        return self.pos().y()