from PyQt5 import uic
from PyQt5.QtWidgets import QMainWindow, QApplication, QWidget


from DrawArea import DrawArea, DEFAULT_NAME


class Ui(QMainWindow):
    def __init__(self):
        super(Ui, self).__init__() # Call the inherited classes __init__ method
        uic.loadUi('src/mainWindow.ui', self) # Load the .ui file
        self.draw_areas = []
        self.draw_area = None

        self.addNewTab()

        self.width_spinBox.setValue(0)
        self.height_spinBox.setValue(0)

        buttons = {
            "Wall" : self.one_wall_button,
            "BoxedWall" : self.boxed_walls_button,
            "Character" : self.person_button,
            "Drone" : self.drone_button,
            "NoComZone" : self.no_com_button,
            "KillZone" : self.kill_zone_button,
            "NoSensorZone" : self.no_sensor_button,
            "ReturnArea" : self.return_area_button,
            "RescueCenter" : self.rescue_center_button
        }

        # Connect the buttons to the drawing area
        for name, button in buttons.items():
            button.clicked.connect(lambda _, name=name: self.setChosenEntity(name))

        self.width_spinBox.valueChanged.connect(lambda value: self.setNewScene(value, None))
        self.height_spinBox.valueChanged.connect(lambda value: self.setNewScene(None, value))

        self.draw_tabWidget.currentChanged.connect(self.onTabChangeEvent)
        self.draw_tabWidget.tabCloseRequested.connect(self.onTabCloseEvent)

        file_menu = self.menuBar().addMenu("&File")
        file_menu.addAction("New", self.addNewTab)
        file_menu.addAction("Clear", self.clearCurrentTab)
        file_menu.addAction("Save", self.save)
        file_menu.addAction("Export", self.draw_area.export)
        file_menu.addSeparator()
        file_menu.addAction("Suppr", self.draw_area.remove_last)
        file_menu.addAction("Exit", self.close)

        debug_menu = self.menuBar().addMenu("&Debug")
        debug_menu.addAction("Print Area", self.print_area)

    def print_area(self):
        print(self.draw_area.get_json())

    def setChosenEntity(self, name):
        self.draw_area.chosen_entity = name

    def clearCurrentTab(self):
        if self.draw_area:
            self.draw_area.removeAll()

    def addNewTab(self, name="Unsaved*"):
        widget = QWidget()
        self.draw_area = DrawArea(name, widget)
        self.draw_areas.append(self.draw_area)

        self.draw_tabWidget.insertTab(self.draw_tabWidget.count() - 1, widget, name)
        self.draw_tabWidget.setCurrentIndex(self.draw_tabWidget.count() - 2)

    def onTabChangeEvent(self, index):
        if index == self.draw_tabWidget.count() - 1:
            self.addNewTab()
        else:
            self.draw_area = self.draw_areas[index]
            self.width_spinBox.setValue(int(self.draw_area.sceneRect().width()))
            self.height_spinBox.setValue(int(self.draw_area.sceneRect().height()))

    def onTabCloseEvent(self, index):
        self.draw_tabWidget.currentChanged.disconnect()
        if index == self.draw_tabWidget.count() - 1:
            self.draw_tabWidget.currentChanged.connect(self.onTabChangeEvent)
            return

        if self.draw_areas[index].name == DEFAULT_NAME:
            if not self.draw_areas[index].is_empty():
                self.draw_areas[index].save()
        
        self.draw_tabWidget.removeTab(index) # WARNING does not remove the widget
        self.draw_areas.pop(index)

        self.draw_tabWidget.setCurrentIndex(index - 1)

        self.draw_tabWidget.currentChanged.connect(self.onTabChangeEvent)

        if self.draw_tabWidget.count() == 1:
            self.addNewTab()

    def setNewScene(self, w, h):
        if not w:
            w = self.draw_area.sceneRect().width()
        if not h:
            h = self.draw_area.sceneRect().height()
        print(w, h)
        self.draw_area.setSceneRect(0, 0, w, h)
        self.draw_area.resize(int(w * 1.01), int(h * 1.01))

    def save(self):
        # Save the file
        self.draw_area.save()
        self.draw_tabWidget.setTabText(self.draw_tabWidget.currentIndex(), self.draw_area.name)




if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    window = Ui()
    window.show()
    sys.exit(app.exec_())