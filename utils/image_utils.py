import random
from PIL import Image

def process_image(uploaded_file):
    """
    Simulates image processing for track crack detection.
    In a real scenario, this would pass the image to a CNN model.
    
    Returns:
        image (PIL.Image): The loaded image structure
        status (str): 'FAULT' or 'SAFE'
        confidence (float): Artificial confidence percentage (e.g. 95.5)
    """
    image = Image.open(uploaded_file)
    
    # ---------------------------------------------
    # PLACEHOLDER FOR FUTURE CNN MODEL
    # e.g., result = model.predict(image)
    # ---------------------------------------------
    
    # Simulate a fault detection (15% chance of fault for demo purposes)
    is_fault = random.random() < 0.15
    status = "FAULT" if is_fault else "SAFE"
    
    # Simulate an AI confidence score between 85% and 99.9%
    confidence = round(random.uniform(85.0, 99.9), 2)
    
    return image, status, confidence
