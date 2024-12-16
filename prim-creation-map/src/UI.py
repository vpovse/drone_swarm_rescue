import json
import os
from PyQt5 import uic
from PyQt5.QtWidgets import QMainWindow, QApplication, QWidget, QFileDialog, QShortcut
from  PyQt5.QtGui import QKeySequence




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
            "walls" : self.one_wall_button,
            "boxes" : self.boxed_walls_button,
            "persons" : self.person_button,
            "drones" : self.drone_button,
            "no_com_zone" : self.no_com_button,
            "kill_zone" : self.kill_zone_button,
            "no_gps_zone" : self.no_sensor_button,
            "return_area" : self.return_area_button,
            "rescue_center" : self.rescue_center_button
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
        file_menu.addAction("Export", self.export)
        file_menu.addAction("Import...", self.load)
        file_menu.addSeparator()
        file_menu.addAction("Exit", self.close)

        # Associated shortcut
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(self.addNewTab)
        QShortcut(QKeySequence("Ctrl+S"), self).activated.connect(self.save)
        QShortcut(QKeySequence("Ctrl+Shift+S"), self).activated.connect(self.export)
        QShortcut(QKeySequence("Ctrl+O"), self).activated.connect(self.load)
        QShortcut(QKeySequence("Ctrl+Shift+W"), self).activated.connect(self.close)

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

    def load(self):
        file = QFileDialog.getOpenFileName(self, 'Save file', '', 'JSON files (*.json)')
        file = file[0]

        if file == '':
            return

        with open(file, "r") as f:
            json_file = json.load(f)

            self.addNewTab(name=json_file["name"])
            for key in json_file:
                dic = json_file[key]
                print("------------")
                print(key)
                print(dic)
                if key in ["name", "timestep_limit", "walltime_limit"]:
                    pass
                elif key in ["size_area"]:
                    self.width_spinBox.setValue(json_file["size_area"]["width"])
                    self.height_spinBox.setValue(json_file["size_area"]["height"])
                elif key in ["walls"]: # wall
                    for real_dic in dic:
                        self.draw_area.addEntity(real_dic["x"], real_dic["y"], entity=key)
                        self.draw_area.scene().items()[0].setDest(real_dic["x"]+real_dic["width"], real_dic["y"]+real_dic["height"])
                else:
                    if isinstance(dic, list):
                        if key in ["boxes"]: # Box wall
                            for real_dic in dic:
                                self.draw_area.addEntity(real_dic["x"], real_dic["y"], entity=key, size=(real_dic["width"], real_dic["height"]))
                        else: # Perso and drones
                            for real_dic in dic:
                                self.draw_area.addEntity(real_dic["x"], real_dic["y"], entity=key)
                    else: # Special zones
                        self.draw_area.addEntity(dic["x"], dic["y"], entity=key, size=(dic["width"], dic["height"]))

    def export(self):
        self.save()
        self.draw_area.export()











if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    window = Ui()
    window.show()
    sys.exit(app.exec_())