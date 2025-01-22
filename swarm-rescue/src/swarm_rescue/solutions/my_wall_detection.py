import numpy as np

# self.walls = []  # Added
        
def get_lidar_points(lidar : list, position : list, compass : float) -> np.ndarray[list]:  # Added
    """
    Gives the position of the detected walls within the wall map
    
    Arguments:
    - lidar (list of 181 float) : list of all the point found by the lidar
    - position (list of 2 float) : Position of the drone
    - compass (float) : Orientation of the drone

    Returns:
    the list of less than 181 wall positions
    """

    # Delete everything above 270 cm
    EMPTY_THRESHOLD = 270
    lidar = np.array(lidar)
    lidar = np.delete(lidar, np.where(lidar >= EMPTY_THRESHOLD)[0])

    # Get all the angles
    angles = (
        np.linspace(0, 2 * np.pi, len(lidar), endpoint=False)
        + compass
    )   % 2 * np.pi

    # Get the cartesian coordinates
    xs = - (lidar * np.cos(angles) - position[0])
    ys = - (lidar * np.sin(angles) - position[1])

    # Put all the data into one list
    cartesian_points = np.stack([np.array(xs), np.array(ys)]).T

    return cartesian_points
