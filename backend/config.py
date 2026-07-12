import os

# Define the global OCR engine to use. 
# Supported values: "easy", "paddle"
OCR_ENGINE = os.getenv("OCR_ENGINE", "paddle")
