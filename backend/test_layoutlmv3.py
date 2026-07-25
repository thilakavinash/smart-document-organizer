import cv2

from app.services.layoutlmv3.layout_engine import LayoutLMv3Engine

image = cv2.imread(
    r"C:\Users\a\Downloads\organized_documents (7)\Electricity_Bill\Electricity_Bill_DharamVeerPuri_Jun2025.jpg"
)

engine = LayoutLMv3Engine()

print("Model Loaded")

print(engine.model.config.hidden_size)