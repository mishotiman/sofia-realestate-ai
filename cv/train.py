import torch # PyTorch, the deep learning framework
import torch.nn as nn # neural network building blocks
from torchvision import datasets, transforms, models
# datasets - loads images from folders automatically
# transforms - resizes and normalizes images
# models - pretrained models like ResNet18
import os


transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

dataset = datasets.ImageFolder(root="../data/training", transform = transform)

train_size = int(0.8 * len(dataset)) # take 80% of images for training
val_size = len(dataset) - train_size # remaining 20% is for validation

# randomly split dataset into two parts. Some images go for training,
# the rest to validation. Both sets get a mix of all caregories
train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])

# DataLoader feeds images to the model in batches of 16 at a time
train_loader = torch.utils.data.DataLoader(train_dataset, batch_size = 16, shuffle = True)

val_loader = torch.utils.data.DataLoader(val_dataset, batch_size = 16, shuffle = False)

