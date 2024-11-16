import random
import math

from gymnasium.spaces import Box, Dict, Discrete, MultiBinary, MultiDiscrete, Sequence
import gymnasium as gym
import numpy as np

from maps.map_intermediate_01 import MyMapIntermediate01
from spg_overlay.reporting.score_manager import ScoreManager
from solutions.my_drone_eval import MyDroneEval
from spg_overlay.gui_map.gui_sr import GuiSR
from spg_overlay.reporting.data_saver import DataSaver
from spg_overlay.entities.sensor_disablers import ZoneType

from solutions.my_drone_random import MyDroneRandom


class MyDrone(MyDroneEval):
    def __init__(self, identifier=None, misc_data=None, **kwargs):
        super().__init__(identifier, misc_data, **kwargs)

    def define_message_for_all(self):
        return "Hi"

    def control(self):
        # print(env.action_space.sample())
        self._get_obs()

        return env.action_space.sample()

    def _get_obs(self):
        # Grasped object ?
        gps = self.measured_gps_position()
        compass = self.measured_compass_angle()
        velocity = self.measured_velocity()  # (2,)
        angular_vel = self.measured_angular_velocity()
        semantic = self.semantic_values()
        lidar = self.lidar_values()
        odom = self.odometer_values()

        print(odom)

        self.observation_space = {
            "lidar": lidar,
            "semantic": semantic,
            "gps_x": gps[0],
            "gps_y": gps[1],
            "compass_angle": compass,
            "odometer": {
                "dist_travel": odom[0],  # TODO : Max is not accurate
                "alpha": odom[1],
                "theta": odom[2],
            },
        }


class MapEnv(gym.Env):
    metadata = {"render_modes": ["human"], "render_fps": 4}  # TODO : Other ?

    def __init__(self, map, render_mode=None):
        super().__init__()

        self.map = map()
        playground = self.map.construct_playground(drone_type=MyDrone)
        self.gui = GuiSR(playground=playground, the_map=self.map)

        self.gui.set_caption("Window title")

        self.map.explored_map.reset()

        # TODO add map
        self.observation_space = Dict(
            {
                "lidar": Discrete(181),
                "semantic": Sequence(
                    Dict(
                        {
                            "distance": Discrete(1),
                            "angle": Box(low=-np.pi, high=np.pi, shape=(1,)),
                            "entity_type": Discrete(1),  # TODO : Max is not accurate
                            "grasped": Discrete(1),
                        }
                    )
                ),
                "gps_x": Box(
                    low=-self.map.size_area[0] / 2,
                    high=self.map.size_area[0] / 2,
                    dtype=int,
                ),  # TODO : discrete ?
                "gps_y": Box(
                    low=-self.map.size_area[1] / 2,
                    high=self.map.size_area[1] / 2,
                    dtype=int,
                ),
                "compass_angle": Box(low=-np.pi, high=np.pi),
                "odometer": Dict(
                    {
                        "dist_travel": Box(
                            low=0, high=200
                        ),  # TODO : Max is not accurate
                        "alpha": Box(low=-np.pi, high=np.pi),
                        "theta": Box(low=-np.pi, high=np.pi),
                    }
                ),
            }
        )

        self.action_space = Dict(
            {
                "forward": Box(low=-1.0, high=1.0),
                "lateral": Box(low=-1.0, high=1.0),
                "rotation": Box(low=-1.0, high=1.0),
                "grasper": Discrete(2),
            }
        )

    def step(self, action):
        """
        Note : action est un argument non utilisé à cause
        """
        reward = 0
        observation = 0
        info = 0
        return observation, reward, False, False, info

    def render(self):
        # Render done by start
        pass

    def reset(self, seed=None, options=None):
        pass

        observation = None
        info = None
        return observation, info

    def close(self):
        pass

    def start(self):
        try:
            # this function below is a blocking function until the round is finished
            self.gui.run()
        except Exception as error:
            self.gui.close()

    def _get_info(self):
        pass


env = MapEnv(MyMapIntermediate01)
observation, info = env.reset()
env.start()
