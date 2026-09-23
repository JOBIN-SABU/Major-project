import os
import json
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.utils import img_to_array, load_img
from django.conf import settings
from io import BytesIO

MODEL_DIR = os.path.join(settings.BASE_DIR, 'marketplace', 'ml_models')
MODEL_PATH = os.path.join(MODEL_DIR, 'crop_doctor_model.h5')
CLASS_NAMES_PATH = os.path.join(MODEL_DIR, 'class_names.json')

# Loaded once when Django starts — NOT reloaded on every request
_model = None
_class_names = None


{
  "detail": "Authentication credentials were not provided."
}

def get_model():
    global _model, _class_names
    if _model is None:
        _model = load_model(MODEL_PATH)
        with open(CLASS_NAMES_PATH, 'r') as f:
            _class_names = json.load(f)
    return _model, _class_names


def predict_disease(image_file):
    model, class_names = get_model()

    img = load_img(
        BytesIO(image_file.read()),
        target_size=(160, 160)
    )

    img_array = img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)

    predictions = model.predict(img_array)[0]
    predicted_index = int(np.argmax(predictions))
    confidence = float(predictions[predicted_index])

    return {
        'disease': class_names[predicted_index],
        'confidence': round(confidence * 100, 2),
        'all_predictions': {
            class_names[i]: round(float(predictions[i]) * 100, 2)
            for i in range(len(class_names))
        }
    }