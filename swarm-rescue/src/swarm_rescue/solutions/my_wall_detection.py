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

    # Delete everything above 270 cm
    EMPTY_THRESHOLD = 270
    filtered_lidar = [x for x in lidar if x < EMPTY_THRESHOLD]

    
    np.savetxt("lidar_polar_points.txt", np.array(filtered_lidar))

    # Get all the angles
    angles = [(2 * np.pi * i / len(filtered_lidar) + compass) % (2 * np.pi) for i in range(len(filtered_lidar))]

    # Get the cartesian coordinates
    cartesian_points = []
    for angle, dist in zip(angles, filtered_lidar):
        x = - (dist * np.cos(angle) - position[0])
        y = - (dist * np.sin(angle) - position[1])
        cartesian_points.append([x, y])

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