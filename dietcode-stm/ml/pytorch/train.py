import os
import torch
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import csv

from ml.pytorch.model import PhysicsInformedTrajectoryModel
from ml.pytorch.physics_loss import PhysicsInformedLoss

class TrajectoryDataset(Dataset):
    def __init__(self, csv_file):
        self.data = []
        if os.path.exists(csv_file):
            with open(csv_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.data.append({
                        'x': torch.tensor([
                            float(row['rx0']), float(row['ry0']), float(row['rz0']),
                            float(row['vx0']), float(row['vy0']), float(row['vz0']),
                            float(row['delta_t'])
                        ], dtype=torch.float32),
                        'y': torch.tensor([
                            float(row['rx1']), float(row['ry1']), float(row['rz1']),
                            float(row['vx1']), float(row['vy1']), float(row['vz1'])
                        ], dtype=torch.float32)
                    })
                    
    def __len__(self):
        return len(self.data)
        
    def __getitem__(self, idx):
        return self.data[idx]['x'], self.data[idx]['y']

def train_model(data_path="data/synthetic_trajectory_data.csv", model_dir="models/pytorch", epochs=10):
    os.makedirs(model_dir, exist_ok=True)
    
    dataset = TrajectoryDataset(data_path)
    if len(dataset) == 0:
        print("No training data found.")
        return
        
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    
    model = PhysicsInformedTrajectoryModel()
    criterion = PhysicsInformedLoss(lambda_physics=0.1)
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    
    print("Starting PyTorch training...")
    
    for epoch in range(epochs):
        model.train()
        total_loss, total_l_data, total_l_physics = 0, 0, 0
        for x, y in train_loader:
            optimizer.zero_grad()
            
            pred = model(x)
            
            initial_state = x[:, :6]
            delta_t = x[:, 6:7]
            
            loss, l_data, l_physics = criterion(initial_state, delta_t, pred, y)
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            total_l_data += l_data.item()
            total_l_physics += l_physics.item()
            
        print(f"Epoch {epoch+1}/{epochs} - Loss: {total_loss/len(train_loader):.4f} "
              f"(Data: {total_l_data/len(train_loader):.4f}, Phys: {total_l_physics/len(train_loader):.4f})")
              
    model_path = os.path.join(model_dir, "model.pth")
    torch.save(model.state_dict(), model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
