import torch
import torch.nn as nn
from torchvision import models, transforms
import psycopg2
import os
from dotenv import load_dotenv
from PIL import Image

load_dotenv(dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env'))

conn = psycopg2.connect(host = os.getenv("DB_HOST"),
                        port = os.getenv("DB_PORT"),
                        dbname = os.getenv("DB_NAME"),
                        user = os.getenv("DB_USER"),
                        password = os.getenv("DB_PASSWORD"))
cur = conn.cursor()

# Loading the saved NN model
model = models.resnet18(weights = None) # don't download pretrained weights
model.fc = nn.Linear(model.fc.in_features, 5) # same structure as training
model.load_state_dict(torch.load("../data/model_resnet18.pth")) # load our trained weights
model.eval() # evaluation mode ON

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

for filename in os.listdir("../data/images"):
    image = Image.open(f"../data/images/{filename}").convert("RGB")
    image_id = filename.replace(".jpg", "")

    image_tensor = val_transform(image)
    image_tensor = image_tensor.unsqueeze(0)

    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.softmax(outputs, dim = 1)
        confidence, predicted_idx = torch.max(probabilities, 1)
    
    classes = ['bathroom', 'bedroom', 'interior', 'kitchen', 'other']
    image_type = classes[predicted_idx.item()]
    confidence_score = confidence.item()

    cur.execute(
        # TODO: save to the database
    )
    conn.commit()
    print(f"{filename}: {image_type} ({confidence_score:.2%})")


cur.close()
conn.close()