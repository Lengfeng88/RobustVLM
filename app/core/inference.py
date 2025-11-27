import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter
import os

CIFAR10_CLASSES = [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
]

class EdgeGuardInference:
    def __init__(self, model_path="models/model.onnx"):
        self.session = ort.InferenceSession(model_path)
        print(f"✅ ONNX model loaded from {model_path}")

    def compute_blur_score(self, pil_img):
        gray = pil_img.convert('L')
        edge = gray.filter(ImageFilter.FIND_EDGES)
        arr = np.array(edge)
        return float(np.var(arr))

    def preprocess(self, pil_img):
        img = pil_img.resize((32, 32))
        img = np.array(img, dtype=np.float32)
        img = img / 255.0
        mean = np.array([0.4914, 0.4822, 0.4465], dtype=np.float32)
        std = np.array([0.2470, 0.2435, 0.2616], dtype=np.float32)
        img = (img - mean) / std
        img = np.transpose(img, (2, 0, 1))
        return np.expand_dims(img, axis=0)

    def predict(self, image_path: str):
        pil_img = Image.open(image_path).convert("RGB")
        input_tensor = self.preprocess(pil_img)
        outputs = self.session.run(None, {"input": input_tensor})[0]
        probs = np.exp(outputs[0]) / np.sum(np.exp(outputs[0]))
        pred_class = int(np.argmax(probs))
        confidence = float(np.max(probs))
        blur_score = self.compute_blur_score(pil_img)
        filename = os.path.basename(image_path)
        corruption_type = filename.split('_')[0] if '_' in filename else "clean"
        return {
            "predicted_class": pred_class,
            "class_name": CIFAR10_CLASSES[pred_class],
            "confidence": confidence,
            "blur_score": blur_score,
            "corruption_type": corruption_type
        }