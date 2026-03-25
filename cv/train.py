import torch # PyTorch, the deep learning framework
import torch.nn as nn # neural network building blocks
from torchvision import datasets, transforms, models
# datasets - loads images from folders automatically
# transforms - resizes and normalizes images
# models - pretrained models like ResNet18
import os


train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

dataset = datasets.ImageFolder(root="../data/training", transform=train_transform)

train_size = int(0.8 * len(dataset)) # take 80% of images for training
val_size = len(dataset) - train_size # remaining 20% is for validation

# randomly split dataset into two parts. Some images go for training,
# the rest to validation. Both sets get a mix of all caregories
train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])

# DataLoader feeds images to the model in batches of 16 at a time
train_loader = torch.utils.data.DataLoader(train_dataset, batch_size = 16, shuffle = True)

val_loader = torch.utils.data.DataLoader(val_dataset, batch_size = 16, shuffle = False)

model = models.resnet18(weights='DEFAULT')
num_features = model.fc.in_features
# Replaces the final layer. The original outputs 1000 categories (ImageNet).
# We replace it with a new layer that outputs 5 (kitchen, bathroom, bedroom, interior, other).
# Everything before this layer stays frozen with its pretrained knowledge.
model.fc = nn.Linear(num_features, 5)

# freeze pretrained layers
for param in model.parameters():
    param.requires_grad = False
for param in model.fc.parameters():
    param.requires_grad = True

# Checks if you have a GPU available. "cuda" = NVIDIA GPU, "cpu" = regular processor.
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device) # Moves the model to whichever device was detected

# the loss function -- cross entropy is standard for classification tasks.
criterion = nn.CrossEntropyLoss()
# The optimizer — adjusts the model's weights to reduce the loss.
# Adam is a popular choice. lr=0.001 is the learning rate — how big each adjustment step is.
optimizer = torch.optim.Adam(model.parameters(), lr = 0.001)


# training loop. Model learn here.
num_epochs = 10 # epoch = one full pass through all training images

for epoch in range(num_epochs):
    model.train() # training mode ON - training-specific features available

    # counters to track performance during this epoch
    running_loss = 0.0 # total error
    correct = 0 # right predictions
    total = 0 # all predictions

    for images, labels in train_loader: # images = pixel data, labels = correct caregory (0-4)
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()

        # forward pass -- feeds the images through the model
        # outputs - contains model's predictions for each image
        outputs = model(images)


        loss = criterion(outputs, labels) # caulculates how wrong the predictions are compared to the true labels
        loss.backward() # backward pass, calculates gradients
        optimizer.step() # adjusts weights using gradients

        running_loss += loss.item()
        _, predicted = torch.max(outputs, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()
    
    # Prints progress after each epoch
    train_acc = 100 * correct / total
    print(f"Epoch {epoch + 1}/{num_epochs} - Loss: {running_loss:.4f} - Accuracy: {train_acc:.1f}%")


    # evaluation mode ON - disables training-specific features
    model.eval()

    val_correct = 0
    val_total = 0

    # tells Pytorch "don't calculate gradients" -- saves memory and speeds up evaluation since we're not learning here
    # just measuring, not learning!
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
            val_total += labels.size(0)
            val_correct += (predicted == labels).sum().item()
    
    val_acc = 100 * val_correct / val_total
    print(f"    Validation Accuracy: {val_acc:.1f}%")

# after the entire epoch loop, save model
torch.save(model.state_dict(), "../data/model_resnet18.pth")
print(f"Model saved! Classes: {dataset.classes}")