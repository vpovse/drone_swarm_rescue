import numpy as np

# self.walls = []  # Added
        
def format_lidar_points(lidar : list, position : list, compass : float) -> np.ndarray[list[float, float]]:
    """
    Gives the position of the detected walls within the wall map
    
    Arguments:
    - lidar (list of 181 float) : list of all the point found by the lidar
    - position (list of 2 float) : Position of the drone
    - compass (float) : Orientation of the drone

    Returns:
    the list of less than 181 wall positions
    """

    EMPTY_THRESHOLD = 270
    lidar = np.array(lidar)
    filtered_lidar = lidar

    np.savetxt("lidar_polar_points.txt", np.array(lidar))
    np.savetxt("lidar_polar_points_2.txt", np.array(filtered_lidar))

    # Get all the angles
    angles = (
        np.linspace(0, 2 * np.pi, len(filtered_lidar), endpoint=False)
        + compass
    )   % (2 * np.pi)

    # Get the cartesian coordinates
    xs = - (filtered_lidar * np.cos(angles) - position[0])
    ys = - (filtered_lidar * np.sin(angles) - position[1])

    # Delete everything above 270 cm
    mask = filtered_lidar <= EMPTY_THRESHOLD
    xs = xs[mask]
    ys = ys[mask]

    # Put all the data into one list
    cartesian_points = np.stack([np.array(xs), np.array(ys)]).T

    return cartesian_points

def update_walls(walls : dict[tuple[int, int], int], lidar : list, position : list, compass : float) -> list:
    """
    Update the walls with the new ones
    To be used at the beggining of control
    """

    new_wall : np.ndarray = format_lidar_points(lidar, position, compass)

    np.savetxt("lidar_points.txt", new_wall)

    # Mark new wall points
    for x, y in new_wall:
        walls[(int(x), int(y))] = 1  # Mark as wall

    return walls