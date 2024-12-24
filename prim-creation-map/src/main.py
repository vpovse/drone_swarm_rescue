import sys
from PyQt5.QtWidgets import QApplication

from DroneSimulatorApp import DroneSimulatorApp



if __name__ == '__main__':
    app = QApplication(sys.argv)
    view = DroneSimulatorApp()
    view.show()
    sys.exit(app.exec_())
