import torch
import torch.nn as nn


class BinaryCNN1D(nn.Module):
    """Classifieur binaire (0 = BENIGN, 1 = ATTACK) pour 78 variables CICIDS2017."""

    def __init__(self, num_classes: int = 2):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv1d(1, 64, kernel_size=3, padding=1),      # 0
            nn.BatchNorm1d(64),                              # 1
            nn.ReLU(inplace=True),                           # 2
            nn.Conv1d(64, 64, kernel_size=3, padding=1),     # 3
            nn.BatchNorm1d(64),                              # 4
            nn.ReLU(inplace=True),                           # 5
            nn.MaxPool1d(kernel_size=2),                     # 6
            nn.Dropout(0.25),                                # 7
            nn.Conv1d(64, 128, kernel_size=3, padding=1),    # 8
            nn.BatchNorm1d(128),                             # 9
            nn.ReLU(inplace=True),                           # 10
            nn.Conv1d(128, 128, kernel_size=3, padding=1),   # 11
            nn.BatchNorm1d(128),                             # 12
            nn.ReLU(inplace=True),                           # 13
            nn.MaxPool1d(kernel_size=2),                     # 14
            nn.Dropout(0.25),                                # 15
            nn.Conv1d(128, 256, kernel_size=3, padding=1),   # 16
            nn.BatchNorm1d(256),                             # 17
            nn.ReLU(inplace=True),                           # 18
        )
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.classifier = nn.Sequential(
            nn.Flatten(),                                    # 0
            nn.Linear(256, 128),                             # 1
            nn.BatchNorm1d(128),                             # 2
            nn.ReLU(inplace=True),                           # 3
            nn.Dropout(0.5),                                 # 4
            nn.Linear(128, num_classes),                     # 5
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.ndim == 2:
            x = x.unsqueeze(1)  # (batch, 78) -> (batch, 1, 78)
        x = self.features(x)
        x = self.pool(x)
        return self.classifier(x)


class AttackCNN1D(nn.Module):
    """Classifieur multi-classes (14 catégories d'attaques CICIDS2017)."""

    def __init__(self, num_classes: int = 14):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv1d(1, 64, kernel_size=3, padding=1),      # 0
            nn.BatchNorm1d(64),                              # 1
            nn.ReLU(inplace=True),                           # 2
            nn.Conv1d(64, 64, kernel_size=3, padding=1),     # 3
            nn.BatchNorm1d(64),                              # 4
            nn.ReLU(inplace=True),                           # 5
            nn.MaxPool1d(kernel_size=2),                     # 6
            nn.Dropout(0.25),                                # 7
            nn.Conv1d(64, 128, kernel_size=3, padding=1),    # 8
            nn.BatchNorm1d(128),                             # 9
            nn.ReLU(inplace=True),                           # 10
            nn.Conv1d(128, 128, kernel_size=3, padding=1),   # 11
            nn.BatchNorm1d(128),                             # 12
            nn.ReLU(inplace=True),                           # 13
            nn.MaxPool1d(kernel_size=2),                     # 14
            nn.Dropout(0.25),                                # 15
            nn.Conv1d(128, 256, kernel_size=3, padding=1),   # 16
            nn.BatchNorm1d(256),                             # 17
            nn.ReLU(inplace=True),                           # 18
            nn.Conv1d(256, 256, kernel_size=3, padding=1),   # 19
            nn.BatchNorm1d(256),                             # 20
            nn.ReLU(inplace=True),                           # 21
        )
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.classifier = nn.Sequential(
            nn.Flatten(),                                    # 0
            nn.Linear(256, 256),                             # 1
            nn.BatchNorm1d(256),                             # 2
            nn.ReLU(inplace=True),                           # 3
            nn.Dropout(0.5),                                 # 4
            nn.Linear(256, 128),                             # 5
            nn.BatchNorm1d(128),                             # 6
            nn.ReLU(inplace=True),                           # 7
            nn.Dropout(0.5),                                 # 8
            nn.Linear(128, num_classes),                     # 9
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.ndim == 2:
            x = x.unsqueeze(1)  # (batch, 78) -> (batch, 1, 78)
        x = self.features(x)
        x = self.pool(x)
        return self.classifier(x)