import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
import random

class DWA:
    def __init__(self, map_size : None, max_speed, max_rot):
        # Robot characteristics
        self.max_speed = max_speed
        self.min_speed = 0.1  # Ensure non-zero speed
        self.max_rot = max_rot
        self.min_rot = -max_rot

        # DWA
        self.dwa_window_size = 150

    def next_step(self, drone_pos, drone_rot, goal_pos, lidar, debug=False):
        # Process Lidar data and obstacles
        lidar = self.get_important_lidar(lidar)

        # Evaluate the best rotation and scores
        best_rot, scores = self.evaluate_next_pos(drone_pos, drone_rot, lidar, goal_pos)

        # Dynamic speed control (reduce speed near obstacles)
        obstacle_distance = np.min(lidar)
        speed = max(self.min_speed, self.max_speed * (obstacle_distance / 300))

        # Smooth rotation adjustment
        # best_rot -= drone_rot
        best_rot = max(self.min_rot, min(self.max_rot, best_rot))

        if debug:
            self.plot_map(drone_pos, drone_rot, goal_pos, lidar, scores)

        return speed, best_rot

    def get_important_lidar(self, lidar):
        # Keep only Lidar rays in the front (90° field of view)
        return np.array(lidar[45:135])

    def evaluate_next_pos(self, drone_pos, drone_rot, lidar, goal_pos, next_pos_dist=15):
        best_rot = None
        best_score = -np.inf
        scores = []

        for i, ray in enumerate(lidar):
            # Convert index to angle (-π to π)
            angle = -np.pi + (i / len(lidar)) * 2 * np.pi

            # Predict the next position based on this angle
            pos = np.array(drone_pos) + np.array([np.cos(angle), np.sin(angle)]) * next_pos_dist

            # Evaluate the position
            score = self.evaluate_one_position(pos, goal_pos, ray)
            scores.append(score)

            # Update the best rotation
            if score > best_score:
                best_score = score
                best_rot = angle

        # Normalize scores for debugging (0 to 1 scale)
        scores = (np.array(scores) - min(scores)) / (max(scores) - min(scores) + 1e-5)

        return best_rot, scores

    def evaluate_one_position(self, next_pos, goal_pos, lidar_dist):
        # Weights for scoring
        goal_weight = -5.0
        obstacle_weight = 0
        # obstacle_weight = 0

        if lidar_dist < 150:
            return -100000 + obstacle_weight * lidar_dist
        else:
            return goal_weight * np.linalg.norm(np.array(goal_pos) - np.array(next_pos))


        # Goal distance score
        goal_distance = np.linalg.norm(np.array(goal_pos) - np.array(next_pos))
        goal_score = goal_weight * goal_distance

        # Obstacle avoidance score
        obstacle_score = obstacle_weight * lidar_dist

        print(goal_score, obstacle_score)

        # Combine scores
        return goal_score + obstacle_score









    # def plot_map(self, drone_pos, drone_rot, goal_pos, lidar, scores):
    #     plt.figure(figsize=(10, 10))
    #     plt.plot(drone_pos[0], drone_pos[1], 'bo', markersize=10, label="Drone")
    #     plt.plot(goal_pos[0], goal_pos[1], 'go', markersize=10, label="Goal")

    #     # Plot Lidar data
    #     angles = np.linspace(-np.pi / 4, np.pi / 4, len(lidar))
    #     lidar_x = drone_pos[0] + lidar * np.cos(angles + drone_rot)
    #     lidar_y = drone_pos[1] + lidar * np.sin(angles + drone_rot)
    #     plt.scatter(lidar_x, lidar_y, c="red", label="Lidar Points")

    #     # Plot scores
    #     scores_angles = np.linspace(-np.pi / 4, np.pi / 4, len(scores))
    #     scores_x = drone_pos[0] + 20 * np.cos(scores_angles + drone_rot)
    #     scores_y = drone_pos[1] + 20 * np.sin(scores_angles + drone_rot)
    #     plt.scatter(scores_x, scores_y, c=scores, cmap="viridis", label="Scores")

    #     plt.xlim(-self.map_size[0] / 2, self.map_size[0] / 2)
    #     plt.ylim(-self.map_size[1] / 2, self.map_size[1] / 2)
    #     plt.gca().set_aspect('equal', adjustable='box')
    #     plt.legend()
    #     plt.grid()
    #     plt.show()


# Tkinter Application
# class Application(tk.Frame):
#     def __init__(self, master=None):
#         super().__init__(master)
#         self.master = master
#         self.pack()
#         self.create_widgets()

#     def create_widgets(self):
#         self.start_pos_x = tk.Scale(self, from_=-300, to=300, orient=tk.HORIZONTAL, label="Start X")
#         self.start_pos_x.pack(side="top")
#         self.start_pos_y = tk.Scale(self, from_=-300, to=300, orient=tk.HORIZONTAL, label="Start Y")
#         self.start_pos_y.pack(side="top")
#         self.rot = tk.Scale(self, from_=-180, to=180, orient=tk.HORIZONTAL, label="Rotation (°)")
#         self.rot.pack(side="top")

#         self.move_button = tk.Button(self, text="Move", command=self.move)
#         self.move_button.pack(side="top")

#     def move(self):
#         current_pos = (self.start_pos_x.get(), self.start_pos_y.get())
#         current_rot = np.radians(self.rot.get())
#         _, rot = dwa.next_step(current_pos, current_rot, goal_pos, lidar, debug=True)


# # Main
# if __name__ == "__main__":
#     map_size = (600, 600)
#     start_pos = (0, 0)
#     goal_pos = (random.randint(-300, 300), random.randint(-300, 300))
#     lidar = np.random.uniform(50, 200, 181)  # Simulated Lidar

#     dwa = DWA(map_size, max_speed=1.0, max_rot=0.5)

#     root = tk.Tk()
#     app = Application(master=root)
#     app.mainloop()
