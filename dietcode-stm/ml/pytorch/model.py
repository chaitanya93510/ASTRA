import torch
import torch.nn as nn

class PhysicsInformedTrajectoryModel(nn.Module):
    """
    A PyTorch model that predicts an orbital state (position and velocity)
    given some initial state or features.
    
    For this prototype, it takes an input state [rx, ry, rz, vx, vy, vz]
    and predicts the state [rx, ry, rz, vx, vy, vz] at a future time delta_t.
    """
    def __init__(self, input_dim=7, hidden_dim=64, output_dim=6):
        # input_dim = 6 (state) + 1 (delta_t)
        super(PhysicsInformedTrajectoryModel, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim)
        )
        
    def forward(self, x):
        """
        x is expected to be [batch_size, 7] where features are:
        rx, ry, rz, vx, vy, vz, delta_t
        """
        return self.network(x)
