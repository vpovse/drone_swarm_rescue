import numpy as np

class DWA:
    def __init__(self, max_speed : float, max_rot : float):
        # Robot characteristics
        self.max_speed : float = max_speed
        self.min_speed : float = 0.1  # Ensure non-zero speed
        self.max_rot : float = max_rot
        self.min_rot : float = -max_rot

    def next_step(self, drone_pos, drone_rot, goal_pos, lidar, debug=False):
        """
        Calculate the next step for the drone position

        Args:
            - drone_pos (tuple(float, float)) : Position of the drone
            - drone_rot (float) : Orientation du drone
            - goal_pos (tuple(float, float)) : Position de l'objectif
            - lidar (list(181)) : liste des distances calculées par le lidar

        Returns : 
            - speed (float) : The speed to have
            - rot (float) : The rot of the drone
            - scores (list(181)) : For debug purposes
        """

        # Evaluate the best rotation and scores
        best_rot, scores = self.evaluate_next_pos(drone_pos, drone_rot, goal_pos, lidar)

        # Dynamic speed control (reduce speed near obstacles)
        obstacle_distance = np.min(lidar)
        speed = max(self.min_speed, self.max_speed * (obstacle_distance / 300))

        # Smooth rotation adjustment
        #print(best_rot)
        best_rot = max(self.min_rot, min(self.max_rot, best_rot))

        return speed, best_rot, scores

    def evaluate_next_pos(self, drone_pos, drone_rot, goal_pos, lidar, next_pos_dist=15):
        """
        Get the next best position and orientation

        Args:
            - drone_pos (tuple(float, float)) : Position of the drone
            - drone_rot (float) : Orientation du drone
            - goal_pos (tuple(float, float)) : Position de l'objectif
            - lidar (list(181)) : liste des distances calculées par le lidar

        Returns : 
            - best_rot (float) : Best value to get as rotation. Comprised between -pi and pi
            - scores (list(181)) : list of all the scores around the drone (2pi). For DEBUG
        """

        best_rot = None
        best_score = -np.inf
        scores = []

        for i, ray in enumerate(lidar):
            # Convert index to angle (-π to π)
            angle = -np.pi + (i / len(lidar)) * 2 * np.pi

            # Only keeps between -pi / 2 and pi / 2
            if angle < -np.pi / 2 or angle > np.pi / 2:
                # We don't want any point outside
                # NOTE : don't use -np.inf
                scores.append(-10000)
                continue

            # Predict the next position based on this angle
            pos = np.array(drone_pos) + np.array([np.cos(angle + drone_rot), np.sin(angle + drone_rot)]) * next_pos_dist

            # Evaluate the position
            score = self.evaluate_one_position(pos, goal_pos, ray)
            scores.append(score)

            # Update the best rotation
            if score > best_score:
                best_score = score
                best_rot = angle

        # Normalize scores for debugging (0 to 1 scale)
        scores = (np.array(scores) - min(scores)) / (max(scores) - min(scores) + 1e-5)

        max_scores = np.argmax(scores)
        # Pad the array with zeros on both sides
        padded_scores = np.pad(scores, (2, 2), 'constant', constant_values=0)

        # Use a sliding window sum with a window size of 5
        scores = np.convolve(padded_scores, np.ones(21), 'valid')
        best_rot = -np.pi + (max_scores / len(scores)) * 2 * np.pi

        return best_rot, scores

    def evaluate_one_position(self, next_pos, goal_pos, lidar_dist):
        """
        Calculate a score for one position
        
        Args:
            - next_pos (tuple(float, float)) : Position of evaluation
            - goal_pos(tuple(float, float)) : Aimed position
            - lidar_dist (float) : distance to the nearest wall given by a lidar
            
        Returns : 
            A score of likeliness to go there
        """
        # Weights for scoring
        goal_weight = -1.0
        obstacle_weight = 1.0

        # Goal distance score
        goal_distance = np.linalg.norm(np.array(goal_pos) - np.array(next_pos))
        goal_score = goal_weight * goal_distance

        # Obstacle avoidance score
        obstacle_score = obstacle_weight * lidar_dist

        # Combine scores
        return goal_score + obstacle_score
