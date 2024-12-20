import gc
from typing import Tuple

from spg_overlay.reporting.evaluation import ZonesConfig
from spg_overlay.gui_map.gui_sr import GuiSR

from maps.map_test import notnamed as map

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
        # ZoneType.NO_GPS_ZONE, ZoneType.NO_COM_ZONE, ZoneType.KILL_ZONE
        zones_config: ZonesConfig = (None, None)
        my_map = map(zones_config)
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