from PyQt5.QtWidgets import QGraphicsRectItem, QGraphicsItem
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QPen, QBrush




class ModifiableRectangle(QGraphicsRectItem):
    def __init__(self, rect, color, border=False):
        super().__init__(rect)
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        if border:
            self.setPen(QPen(Qt.black, 2))
        else:
            self.setPen(QPen(Qt.black, -1))
        self.setBrush(QBrush(color))
        self.resizingPart = None
        self.resizing = False
        self.moving = False
        self.moving_offset = (None, None)
        self.resize_handle_size = 8

    def hoverMoveEvent(self, event):
        """Handle the resizing cursor when hovering over the edges of the rectangle"""
        rect = self.rect()
        cursor_pos = event.pos()

        # Check if the cursor is within the resize handle area
        isCursorBottomRight = rect.right() - self.resize_handle_size <= cursor_pos.x() <= rect.right() and rect.bottom() - self.resize_handle_size <= cursor_pos.y() <= rect.bottom()
        isCursorBottomLeft = rect.left() <= cursor_pos.x() <= rect.left() + self.resize_handle_size and rect.bottom() - self.resize_handle_size <= cursor_pos.y() <= rect.bottom()
        isCursorTopRight = rect.right() - self.resize_handle_size <= cursor_pos.x() <= rect.right() and rect.top() <= cursor_pos.y() <= rect.top() + self.resize_handle_size
        isCursorTopLeft = rect.left() <= cursor_pos.x() <= rect.left() + self.resize_handle_size and rect.top() <= cursor_pos.y() <= rect.top() + self.resize_handle_size
        isCursorTop = rect.top() <= cursor_pos.y() <= rect.top() + self.resize_handle_size
        isCursorBottom = rect.bottom() - self.resize_handle_size <= cursor_pos.y() <= rect.bottom()
        isCursorLeft = rect.left() <= cursor_pos.x() <= rect.left() + self.resize_handle_size
        isCursorRight = rect.right() - self.resize_handle_size <= cursor_pos.x() <= rect.right()

        # Set the appropriate cursor
        if isCursorBottomRight or isCursorTopLeft:
            self.setCursor(Qt.SizeFDiagCursor)  # Bottom-right corner for resizing
        elif isCursorBottomLeft or isCursorTopRight:
            self.setCursor(Qt.SizeBDiagCursor)  # Bottom-right corner for resizing
        elif isCursorTop or isCursorBottom:
            self.setCursor(Qt.SizeVerCursor)  # Bottom-right corner for resizing
        elif isCursorLeft or isCursorRight:
            self.setCursor(Qt.SizeHorCursor)  # Bottom-right corner for resizing
        else:
            self.setCursor(Qt.SizeAllCursor)  # Default cursor

        # Set the resizing part
        if isCursorBottomRight:
            self.resizingPart = "BOTTOMRIGHT"
        elif isCursorBottomLeft:
            self.resizingPart = "BOTTOMLEFT"
        elif isCursorTopRight:
            self.resizingPart = "TOPRIGHT"
        elif isCursorTopLeft:
            self.resizingPart = "TOPLEFT"
        elif isCursorTop:
            self.resizingPart = "TOP"
        elif isCursorBottom:
            self.resizingPart = "BOTTOM"
        elif isCursorLeft:
            self.resizingPart = "LEFT"
        elif isCursorRight:
            self.resizingPart = "RIGHT"

    def mousePressEvent(self, event):
        """Detect if the user is clicking on the resize area or moving the item"""
        if self.cursor().shape() in (Qt.SizeFDiagCursor, Qt.SizeBDiagCursor, Qt.SizeVerCursor, Qt.SizeHorCursor):
            self.resizing = True
            self.moving = False
        else:
            # Go in moving mode
            self.resizing = False
            self.moving = True

            # Get the offset between the click and the rectangle
            mouse_x = event.pos().x()
            mouse_y = event.pos().y()
            rect_x = self.rect().x()
            rect_y = self.rect().y()
            self.moving_offset = (mouse_x - rect_x, mouse_y - rect_y)

    def mouseMoveEvent(self, event):
        """Resize or move the rectangle"""
        if self.resizing:
            self.resize(event.pos().x(), event.pos().y())
        else:
            self.move((event.pos().x(), event.pos().y()), self.moving_offset)

    def move(self, dest, offset):
        # Get the rectangle
        rect = self.rect()
        dest_x = dest[0]
        dest_y = dest[1]
        dist_origin_x = offset[0]
        dist_origin_y = offset[1]

        x = dest_x - dist_origin_x
        y = dest_y - dist_origin_y

        # Set the new rectangle
        width = rect.width()
        height = rect.height()
        self.setRect(QRectF(x, y, width, height))

    def resize(self, x, y):
        """Resize the rectangle"""
        rect = self.rect()
        new_x = rect.x()
        new_y = rect.y()
        new_width = rect.width()
        new_height = rect.height()

        # Check each resizing part and calculate new dimensions
        if "TOP" in self.resizingPart:
            delta_y = y - rect.top()
            new_y = rect.y() + delta_y
            new_height -= delta_y
            if new_height < 0:
                new_y = rect.bottom()  # Flip to the bottom
                new_height = abs(new_height)
                self.resizingPart = self.resizingPart.replace("TOP", "BOTTOM")

        if "BOTTOM" in self.resizingPart:
            new_height = y - rect.y()
            if new_height < 0:
                new_y = rect.bottom()  # Flip to the top
                new_height = abs(new_height)
                self.resizingPart = self.resizingPart.replace("BOTTOM", "TOP")

        if "LEFT" in self.resizingPart:
            delta_x = x - rect.left()
            new_x = rect.x() + delta_x
            new_width -= delta_x
            if new_width < 0:
                new_x = rect.right()  # Flip to the right
                new_width = abs(new_width)
                self.resizingPart = self.resizingPart.replace("LEFT", "RIGHT")

        if "RIGHT" in self.resizingPart:
            new_width = x - rect.x()
            if new_width < 0:
                new_x = rect.right()  # Flip to the left
                new_width = abs(new_width)
                self.resizingPart = self.resizingPart.replace("RIGHT", "LEFT")

        # Set the adjusted rectangle with flipped coordinates if necessary
        self.setRect(QRectF(new_x, new_y, new_width, new_height))


    def mouseReleaseEvent(self, event):
        """Reset the resizing state on mouse release"""
        self.resizing = False
        # print(self.rect())
        super().mouseReleaseEvent(event)


    def setDest(self, x, y):
        self.resizing = True
        if self.resizingPart == None:
            self.resizingPart = "BOTTOMRIGHT"
        self.resize(x, y)

    def width(self):
        rect = self.rect()
        return rect.width()

    def height(self):
        rect = self.rect()
        return rect.height()

    def x(self):
        rect = self.rect()
        return rect.x()

    def y(self):
        rect = self.rect()
        return rect.y()