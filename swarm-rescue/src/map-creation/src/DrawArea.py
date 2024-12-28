import json
import os
import copy

from PyQt5.QtWidgets import QGraphicsView, QGraphicsScene, QFileDialog
from PyQt5.QtGui import QTransform
from PyQt5.QtCore import pyqtSignal

from entities.Wall import Wall
from entities.BoxedWall import BoxedWall
from entities.Character import Character
from entities.MovingCharacter import MovingCharacter
from entities.NoComZone import NoComZone
from entities.KillZone import KillZone
from entities.NoSensorZone import NoSensorZone
from entities.ReturnArea import ReturnArea
from entities.RescueCenter import RescueCenter
from entities.Drone import Drone

from mapgen.jinja import generate_map, check_json


DEFAULT_NAME = "Unsaved*"

DEFAULT_JSON = {
    "name" : "Unnamed",
    "timestep_limit" : 2000,
    "walltime_limit" : 120,
    "size_area" : {
        "width" : 0,
        "height" : 0
    },
    "persons" : [
    ],
    "drones" : [],
    "boxes": [],
    "walls": []
}

class DrawArea(QGraphicsView):
    deactivate_button = pyqtSignal(str)

    def __init__(self, name : str = None, parent=None, width=500, height=500):
        super().__init__(parent=parent)
        self.setScene(QGraphicsScene(self))
        self.setSceneRect(0, 0, width, height)
        self.displayed_entities = []
        self.adding_object = False
        self.chosen_entity = None
        self.last_clicked_entity = None

        self.name = DEFAULT_NAME
        if name:
            self.name=name
        self.path = "../swarm_rescue/maps/"

        self.nbCharacter = 0
        self.nbKillZone = 0
        self.nbNoComZone = 0
        self.nbNoSensorZone = 0
        self.nbReturnArea = 0
        self.nbRescueCenter = 0
        self.nbDrone = 0

    def get_width(self):
        return self.sceneRect().width()
    
    def get_height(self):
        return self.sceneRect().height()

    def mousePressEvent(self, event):
        clicked_item = self.scene().itemAt(event.x(), event.y(), QTransform())
        if clicked_item is None and self.chosen_entity is not None:
            self.adding_object = True
            self.addEntity(event.x(), event.y())
        return super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.adding_object = False
        
        # Delete the object if outside of the scope
        width = int(self.get_width())
        height = int(self.get_height())

        if not (0 < event.pos().x() < width) or not (0 < event.pos().y() < height):
            item = self.scene().itemAt(event.x(), event.y(), QTransform())
            if item is not None:
                self.scene().removeItem(item)

        return super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if self.adding_object:
            self.scene().items()[0].setDest(event.x(), event.y())
        return super().mouseMoveEvent(event)

    def addWall(self, x, y):
        wall = Wall(x, y, x, y)
        self.add(wall)

    def addBoxedWall(self, x, y, w=0, h=0):
        wall = BoxedWall(x, y, w, h)
        self.add(wall)

    def addCharacter(self, x, y):
        if self.nbCharacter > Character.MAX:
            return
        self.nbCharacter += 1

        character = Character(x, y)
        self.add(character)

    def addNoComZone(self, x, y, w=0, h=0):
        if self.nbNoComZone > NoComZone.MAX:
            return
        self.nbNoComZone += 1

        zone = NoComZone(x, y, w, h)
        self.add(zone)

    def addKillZone(self, x, y, w=0, h=0):
        if self.nbKillZone > KillZone.MAX:
            return
        self.nbKillZone += 1

        zone = KillZone(x, y, w, h)
        self.add(zone)

    def addNoSensorZone(self, x, y, w=0, h=0):
        if self.nbNoSensorZone > NoSensorZone.MAX:
            return
        self.nbNoSensorZone += 1

        zone = NoSensorZone(x, y, w, h)
        self.add(zone)

    def addReturnArea(self, x, y, w=0, h=0):
        if self.nbReturnArea > ReturnArea.MAX:
            return
        self.nbReturnArea += 1

        zone = ReturnArea(x, y, w, h)
        self.add(zone)

    def addRescueCenter(self, x, y, w=0, h=0):
        if self.nbRescueCenter > RescueCenter.MAX:
            return
        self.nbRescueCenter += 1

        zone = RescueCenter(x, y, w, h)
        self.add(zone)

    def addDrone(self, x, y):
        if self.nbDrone > Drone.MAX:
            return
        self.nbDrone += 1

        drone = Drone(x, y)
        self.add(drone)

    def add(self, entity):
        if not self.name.endswith('*'):
            self.name += '*'
        self.scene().addItem(entity)

    def remove(self, entity):
        self.scene().removeItem(entity)

    def removeAll(self):
        for entity in self.items():
            self.remove(entity)

    def addEntity(self, x, y, entity=None, size=(0, 0)):
        # Set the entity to take into account or not
        if entity is not None:
            self.chosen_entity = entity
        
        w = size[0]
        h = size[1]

        if self.chosen_entity == "walls":
            self.addWall(x, y)
        elif self.chosen_entity == "boxes":
            self.addBoxedWall(x, y, w, h)
        elif self.chosen_entity == "persons":
            self.addCharacter(x, y)
        elif self.chosen_entity == "drones":
            self.addDrone(x, y)
        elif self.chosen_entity == "no_com_zone":
            self.addNoComZone(x, y, w, h)
        elif self.chosen_entity == "kill_zone":
            self.addKillZone(x, y, w, h)
        elif self.chosen_entity == "no_gps_zone":
            self.addNoSensorZone(x, y, w, h)
        elif self.chosen_entity == "return_area":
            self.addReturnArea(x, y, w, h)
        elif self.chosen_entity == "rescue_center":
            self.addRescueCenter(x, y, w, h)
        else:
            raise(Exception(f"Unexpected value to addEntity, got {entity} and {self.chosen_entity}"))

    def is_empty(self):
        return len(self.items()) == 0

    def center_dic_item(self, dic, width, height):
        # Get a copy of the dictionnary
        def copy(dic : dict):
            return dic.copy()
        temp_dic = copy(dic)

        try:
            # x depends on the center of the object and scene
            temp_dic["x"] -= width / 2
            temp_dic["x"] += temp_dic["width"] / 2

            # y depends on the center of the object and scene
            temp_dic["y"] -= height / 2
            temp_dic["y"] += temp_dic["height"] / 2

            # Check that all the values make sens
            temp_dic["x"] = max(temp_dic["x"], -width/2)
            temp_dic["x"] = min(temp_dic["x"],  width/2)
            temp_dic["y"] = max(temp_dic["y"], -height/2)
            temp_dic["y"] = min(temp_dic["y"],  height/2)

            # Rotation if the axis, -- goes ↙
            temp_dic["y"] = -temp_dic["y"]
        except KeyError as err:
            print(f"{dic} had a problem !")
            raise(err)

        return temp_dic

    def get_json(self, centered=False, verbose=False) -> dict:
        # To copy the DEFAULT_JSON, do not remove
        dic = copy.deepcopy(DEFAULT_JSON)

        dic["name"] = self.name

        # Get width
        width = int(self.get_width())
        height = int(self.get_height())
        dic["size_area"]["width"] = width
        dic["size_area"]["height"] = height

        for entity in self.items():
            if verbose:
                print(entity)
            if centered:
                entity_dic = self.center_dic_item(entity.get_dict(), height, width)
            else:
                entity_dic = entity.get_dict()

            if entity.is_return_area():
                dic["return_area"] = entity_dic
            elif entity.is_rescue_center():
                dic["rescue_center"] = entity_dic
            elif entity.is_no_sensor_zone():
                dic["no_gps_zone"] = entity_dic
            elif entity.is_kill_zone():
                dic["kill_zone"] = entity_dic
            elif entity.is_no_com_zone():
                dic["no_com_zone"] = entity_dic
            elif entity.is_drone():
                dic["drones"].append(entity_dic)
            elif entity.is_character():
                dic["persons"].append(entity_dic)
            elif entity.is_boxed_wall():
                dic["boxes"].append(entity_dic)
            elif entity.is_wall():
                dic["walls"].append(entity_dic)

        return dic

    def save(self):
        # Set the name if not set yet
        if self.name == DEFAULT_NAME:
            name = QFileDialog.getSaveFileName(self, 'Save file', '', 'JSON files (*.json)')

            if name[0] == "":
                return

            self.name = os.path.basename(name[0])
            self.path = os.path.dirname(name[0])

            print(self.name)

        # Set the window as saved
        if self.name.endswith('*'):
            self.name = self.name[:-1]

        # Write the informations on the screen to a file
        dic = self.get_json()

        path = os.path.join(self.path, self.name)

        if not path.endswith(".json"):
            if path.endswith(".py"):
                path = path[:-3]
            path += ".json"

        if os.path.exists(path):
            os.remove(path)

        if not os.path.exists(self.path):
            os.makedirs(self.path)

        with open(path, "x") as outfile:
            json.dump(dic, outfile)

    def export(self):
        if not self.name or self.name == "Unsaved*":
            self.save()

        dic = self.get_json(centered=True)

        check = check_json(dic)
        if check is True:
            python_file_name = self.name.split('.')[0] + ".py"
            generate_map(dic, os.path.join(self.path, python_file_name))
        else:
            print(check)



