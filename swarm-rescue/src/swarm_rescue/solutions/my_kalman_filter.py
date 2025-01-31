import numpy as np
from math import isnan

class KalmanFilter:
    def __init__(self, initial_state, initial_covariance, process_noise, measurement_noise):
        self.state = initial_state
        self.covariance = initial_covariance
        self.process_noise = process_noise
        self.measurement_noise = measurement_noise
        
    def set_transition_matrix(self, matrix):
        """Définit la matrice de transition."""
        self.transition_matrix = matrix

    def set_control_matrix(self, matrix):
        """Définit la matrice de contrôle."""
        self.control_matrix = matrix

    def predict(self, control_input):
        """
        Étape de prédiction : mise à jour de l'état basé sur les données de contrôle.
        """
        if isnan(self.state[0]):
            print("First time")
            return  # For the first time

        # Transition linéaire d'état pour le modèle de déplacement
        dx = control_input['dx']
        dy = control_input['dy']
        dtheta = control_input['dtheta']

        F = np.array([[1, 0, -dy],
                      [0, 1, dx],
                      [0, 0, 1]])

        self.state = self.state + np.array([dx, dy, dtheta])
        self.covariance = F @ self.covariance @ F.T + self.process_noise


    def update(self, measurement, measurement_matrix):
        """
        Étape de mise à jour : correction de l'état avec les mesures.
        """
        if isnan(self.state[0]):
            self.state = (measurement[0], measurement[1], 0)

        y = measurement - measurement_matrix @ self.state  # Innovation
        S = measurement_matrix @ self.covariance @ measurement_matrix.T + self.measurement_noise
        K = self.covariance @ measurement_matrix.T @ np.linalg.inv(S)  # Gain de Kalman

        self.state = self.state + K @ y
        I = np.eye(len(self.state))
        self.covariance = (I - K @ measurement_matrix) @ self.covariance

    def position(self) -> list | np.ndarray:
        return self.state[:2]
    
    def orientation(self) -> float:
        return self.state[2]