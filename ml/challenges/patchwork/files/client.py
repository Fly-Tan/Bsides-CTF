"""Federated client."""

import torch
from torch import nn
from torch.nn import functional as F

POSITIONS = 10


class LeNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.Sequential(
            nn.Conv2d(1, 12, kernel_size=5, padding=2, stride=2), nn.Sigmoid(),
            nn.Conv2d(12, 12, kernel_size=5, padding=2, stride=2), nn.Sigmoid(),
            nn.Conv2d(12, 12, kernel_size=5, padding=2, stride=1), nn.Sigmoid(),
        )
        self.fc = nn.Sequential(nn.Linear(12 * 8 * 8, POSITIONS))

    def forward(self, patch):
        return self.fc(self.body(patch).flatten(1))


def load_model(path):
    net = LeNet()
    net.load_state_dict(torch.load(path, weights_only=True))
    return net


def local_update(net, patch, position):
    """patch: float tensor, 1x1x32x32, values in [0, 1]."""
    loss = F.cross_entropy(net(patch), torch.tensor([position]))
    return list(torch.autograd.grad(loss, net.parameters()))


def send(path, update):
    torch.save(update, path)
