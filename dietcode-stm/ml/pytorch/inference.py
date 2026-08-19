import os
import torch
from ml.pytorch.model import PhysicsInformedTrajectoryModel

class PyTorchTrajectoryService:
    def __init__(self, model_path="models/pytorch/model.pth"):
        self.model = PhysicsInformedTrajectoryModel()
        self.model.eval()
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
            
    def predict_state(self, rx, ry, rz, vx, vy, vz, delta_t):
        """
        Predicts the future state given current state and delta_t.
        """
        x = torch.tensor([[rx, ry, rz, vx, vy, vz, delta_t]], dtype=torch.float32)
        with torch.no_grad():
            pred = self.model(x)
            
        p = pred[0].tolist()
        return {
            "predicted_position": p[:3],
            "predicted_velocity": p[3:]
        }
