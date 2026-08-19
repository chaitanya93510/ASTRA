import torch
import torch.nn as nn

MU_EARTH_KM3_S2 = 398600.4418

class PhysicsInformedLoss(nn.Module):
    def __init__(self, lambda_physics=0.1):
        super(PhysicsInformedLoss, self).__init__()
        self.lambda_physics = lambda_physics
        self.mse_loss = nn.MSELoss()

    def forward(self, initial_state, delta_t, predicted_state, target_state):
        """
        Computes L_total = L_data + λ_physics * L_physics
        
        initial_state: [batch_size, 6] (rx, ry, rz, vx, vy, vz)
        delta_t: [batch_size, 1] (seconds)
        predicted_state: [batch_size, 6]
        target_state: [batch_size, 6]
        """
        # L_data measures agreement with known propagated states
        l_data = self.mse_loss(predicted_state, target_state)
        
        # L_physics penalizes violation of the governing orbital dynamics
        # Two-body orbital equation: r'' = -μ * r / |r|³
        
        r_pred = predicted_state[:, :3]
        v_pred = predicted_state[:, 3:]
        
        v_initial = initial_state[:, 3:]
        
        r_norm = torch.norm(r_pred, dim=1, keepdim=True)
        # Acceleration a = -μ * r / |r|³
        a_pred = -MU_EARTH_KM3_S2 * r_pred / (r_norm ** 3)
        
        # Simple physical consistency check (Euler integration approximation)
        # v_pred should roughly equal v_initial + a_pred * delta_t
        # Note: This is an approximation for small delta_t.
        v_physics_expected = v_initial + a_pred * delta_t
        
        l_physics = self.mse_loss(v_pred, v_physics_expected)
        
        l_total = l_data + self.lambda_physics * l_physics
        
        return l_total, l_data, l_physics
