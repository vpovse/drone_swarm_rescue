from enum import Enum

class DroneState(Enum):
    EXPLORE = 1
    RESCUE = 2
    RETURN = 3
    TO_RESCUE_CENTER = 4
    STOPPED = 5
    BACK_HOME = 6