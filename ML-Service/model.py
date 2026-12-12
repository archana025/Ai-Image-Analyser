import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image


# =========================
# DEVICE
# =========================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Using device:", device)


# =========================
# MODEL
# =========================

model = models.efficientnet_b0(
    weights=None
)

num_features = model.classifier[1].in_features

model.classifier = nn.Sequential(
    nn.Dropout(p=0.35),
    nn.Linear(num_features, 2)
)


# =========================
# LOAD TRAINED WEIGHTS
# =========================

model.load_state_dict(
    torch.load(
        "best_ai_detector_v3.pth",
        map_location=device
    )
)

model = model.to(device)

model.eval()

print("V3 model loaded successfully!")


# =========================
# IMAGE TRANSFORM
# =========================

transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# =========================
# PREDICTION
# =========================

def predict_image(image_path):

    image = Image.open(image_path).convert("RGB")

    image_tensor = transform(image)

    image_tensor = image_tensor.unsqueeze(0)

    image_tensor = image_tensor.to(device)

    with torch.no_grad():

        output = model(image_tensor)

        probabilities = torch.softmax(
            output,
            dim=1
        )

    real_probability = probabilities[0][0].item()
    ai_probability = probabilities[0][1].item()

    if ai_probability >= real_probability:
        result = "AI"
    else:
        result = "REAL"

    return {
        "result": result,
        "ai_probability": round(
            ai_probability * 100,
            2
        ),
        "real_probability": round(
            real_probability * 100,
            2
        )
    }