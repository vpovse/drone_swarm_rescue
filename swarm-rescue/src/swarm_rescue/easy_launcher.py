import argparse
import gc
import os
import sys
from typing import Tuple
import traceback

from spg_overlay.entities.sensor_disablers import ZoneType
from spg_overlay.reporting.result_path_creator import ResultPathCreator
from spg_overlay.utils.constants import DRONE_INITIAL_HEALTH
from spg_overlay.reporting.evaluation import EvalConfig, EvalPlan, ZonesConfig
from spg_overlay.reporting.score_manager import ScoreManager
from spg_overlay.reporting.data_saver import DataSaver
from spg_overlay.reporting.team_info import TeamInfo
from spg_overlay.gui_map.gui_sr import GuiSR

from maps.map_intermediate_01 import MyMapIntermediate01
from maps.map_intermediate_02 import MyMapIntermediate02
from maps.map_final_2022_23 import MyMapFinal2022_23
from maps.map_medium_01 import MyMapMedium01
from maps.map_medium_02 import MyMapMedium02

from solutions.my_drone_eval import MyDroneEval


class MyDrone(MyDroneEval):
    pass


class Launcher:
    def go(self):
        """
        The go method in the Launcher class is responsible for running the simulation for different eval_config,
         and calculating the score for each one.
        """
        # gc.collect()

        my_map = MyMapIntermediate01()
        my_playground = my_map.construct_playground(drone_type=MyDrone)
        my_gui = GuiSR(playground=my_playground,
                    the_map=my_map)

        my_gui.set_caption("Window title")

        my_map.explored_map.reset()


        try:
            # this function below is a blocking function until the round is finished
            my_gui.run()
        except Exception as error:
            my_gui.close()



if __name__ == "__main__":
    gc.disable()

    launcher = Launcher()
    launcher.go()