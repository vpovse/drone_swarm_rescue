import sys
from PyQt5.QtWidgets import QApplication

from DrawArea import DrawArea



if __name__ == '__main__':
    app = QApplication(sys.argv)
    view = DrawArea()
    view.show()
    sys.exit(app.exec_())
