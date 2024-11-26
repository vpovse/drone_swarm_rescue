import json
import os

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

    def __init__(self, name, parent=None): 
        super().__init__(parent=parent)
        self.setScene(QGraphicsScene(self))
        self.setSceneRect(0, 0, 500, 500)
        self.displayed_entities = []
        self.adding_object = False
        self.chosen_entity = None
        self.last_clicked_entity = None

        self.name = DEFAULT_NAME
        self.path = ""

        self.nbCharacter = 0
        self.nbKillZone = 0
        self.nbNoComZone = 0
        self.nbNoSensorZone = 0
        self.nbReturnArea = 0
        self.nbRescueCenter = 0
        self.nbDrone = 0

    def mousePressEvent(self, event):
        clicked_item = self.scene().itemAt(event.x(), event.y(), QTransform())
        if clicked_item is None and self.chosen_entity is not None:
            self.adding_object = True
            self.addEntity(event.x(), event.y())
        else:
            self.last_clicked_entity = clicked_item
        return super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.adding_object = False
        return super().mouseReleaseEvent(event)
    
    def mouseMoveEvent(self, event):
        if self.adding_object:
            self.scene().items()[0].setDest(event.x(), event.y())
        return super().mouseMoveEvent(event)

    def addWall(self, x, y):
        wall = Wall(x, y, x, y)
        self.add(wall)

    def addBoxedWall(self, x, y):
        wall = BoxedWall(x, y, x, y)
        self.add(wall)

    def addCharacter(self, x, y):
        if self.nbCharacter > Character.MAX:
            return
        self.nbCharacter += 1

        character = Character(x, y)
        self.add(character)

    def addNoComZone(self, x, y):
        if self.nbNoComZone > NoComZone.MAX:
            return
        self.nbNoComZone += 1

        zone = NoComZone(x, y, 0, 0)
        self.add(zone)

    def addKillZone(self, x, y):
        if self.nbKillZone > KillZone.MAX:
            return
        self.nbKillZone += 1
    
        zone = KillZone(x, y, 0, 0)
        self.add(zone)

    def addNoSensorZone(self, x, y):
        if self.nbNoSensorZone > NoSensorZone.MAX:
            return
        self.nbNoSensorZone += 1
    
        zone = NoSensorZone(x, y, 0, 0)
        self.add(zone)

    def addReturnArea(self, x, y):
        if self.nbReturnArea > ReturnArea.MAX:
            return
        self.nbReturnArea += 1
    
        zone = ReturnArea(x, y, 0, 0)
        self.add(zone)

    def addRescueCenter(self, x, y):
        if self.nbRescueCenter > RescueCenter.MAX:
            return
        self.nbRescueCenter += 1

        zone = RescueCenter(x, y, 0, 0)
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
        self.displayed_entities.append(entity)
        self.scene().addItem(entity)

    def remove_last(self):
        if self.last_clicked_entity:
            entity = self.displayed_entities.remove(self.last_clicked_entity)
            self.scene().removeItem(entity)

    def remove(self, entity):
        self.displayed_entities.remove(entity)
        self.scene().removeItem(entity)

    def removeAll(self):
        for entity in self.displayed_entities:
            self.scene().removeItem(entity)
        self.displayed_entities = []

    def addEntity(self, x, y):
        if self.chosen_entity == "Wall":
            self.addWall(x, y)
        elif self.chosen_entity == "BoxedWall":
            self.addBoxedWall(x, y)
        elif self.chosen_entity == "Character":
            self.addCharacter(x, y)
        elif self.chosen_entity == "Drone":
            self.addDrone(x, y)
        elif self.chosen_entity == "NoComZone":
            self.addNoComZone(x, y)
        elif self.chosen_entity == "KillZone":
            self.addKillZone(x, y)
        elif self.chosen_entity == "NoSensorZone":
            self.addNoSensorZone(x, y)
        elif self.chosen_entity == "ReturnArea":
            self.addReturnArea(x, y)
        elif self.chosen_entity == "RescueCenter":
            self.addRescueCenter(x, y)

    def is_empty(self):
        return len(self.displayed_entities) == 0

    def get_json(self) -> dict:
        # To copy the DEFAULT_JSON, do not remove
        def copy():
            return DEFAULT_JSON.copy()
        dic = copy()
        print(dic)

        dic["name"] = self.name
        dic["size_area"]["width"] = int(self.sceneRect().width())
        dic["size_area"]["height"] = int(self.sceneRect().height())

        for entity in self.displayed_entities:
            if entity.is_return_area():
                dic["return_area"] = entity.get_dict()
            elif entity.is_rescue_center():
                dic["rescue_center"] = entity.get_dict()
            elif entity.is_no_sensor_zone():
                dic["no_gps_zone"] = entity.get_dict()
            elif entity.is_kill_zone():
                dic["kill_zone"] = entity.get_dict()
            elif entity.is_no_com_zone():
                dic["no_com_zone"] = entity.get_dict()
            elif entity.is_drone():
                dic["drones"].append(entity.get_dict())
            elif entity.is_character():
                dic["persons"].append(entity.get_dict())
            elif entity.is_boxed_wall():
                dic["boxes"].append(entity.get_dict())
            elif entity.is_wall():
                dic["walls"].append(entity.get_dict())


        return dic
    
    def offset_dic(self, dic):
        # Get height
        width = dic["size_area"]["width"] / 2
        height = dic["size_area"]["height"] / 2

        # Put the 0, 0 in the middle of the map
        dic["return_area"]["x"] -= width
        dic["return_area"]["y"] -= height
        dic["rescue_center"]["x"] -= width
        dic["rescue_center"]["y"] -= height
        dic["return_area"]["x"] -= width
        dic["return_area"]["y"] -= height
        if "no_gps_zone" in dic:
            dic["no_gps_zone"]["x"] -= width
            dic["no_gps_zone"]["y"] -= height
        if "no_com_zone" in dic:
            dic["no_com_zone"]["x"] -= width
            dic["no_com_zone"]["y"] -= height
        if "kill_zone" in dic:
            dic["kill_zone"]["x"] -= width
            dic["kill_zone"]["y"] -= height 
        for pers in dic["persons"]:
            pers["x"] -= width
            pers["y"] -= height
            for path in pers["path"]:
                path["x"] -= width
                path["y"] -= height
        for drone in dic["drones"]:
            drone["x"] -= width
            drone["y"] -= height
        for box in dic["boxes"]:
            box["x"] -= width
            box["y"] -= height
        for wall in dic["walls"]:
            wall["x"] -= width
            wall["y"] -= height

        return dic

    def save(self):
        # Set the name if not set yet
        if self.name == DEFAULT_NAME:
            name = ("/home/garni/Documents/telecom-paris/se-3A/PRIM/Projet-Prim/prim-creation-map/maps/MapTemp", )

            # name = QFileDialog.getSaveFileName(self, 'Save file', '', 'JSON files (*.json)')

            # if name[0] == "":
            #     return

            self.name = os.path.basename(name[0])
            self.path = os.path.dirname(name[0])

        if self.name.endswith('*'):
            self.name = self.name[:-1]

        dic = self.get_json()

        path = os.path.join(self.path, self.name) + ".json"
        if os.path.exists(path):
            os.remove(path)

        with open(path, "a") as outfile:
            json.dump(dic, outfile)

    def export(self):
        self.save()

        if not self.name:
            return

        dic = self.get_json()

        check = check_json(dic)
        if check is True:
            # print(dic)
            dic = self.offset_dic(dic)
            generate_map(dic, os.path.join(self.path, self.name+".py"))
        else:
            print(check)



