from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import uvicorn
import cv2
import numpy as np

# Import our pipeline modules
from cv.document_detection import detect_document
from cv.preprocessing import enhance_image, segment_regions
from cv.quality import assess_quality
from ocr.extraction import extract_text_from_regions, process_full_image_ocr
from medical_engine.engine import process_medical_entities
from export.pdf_generator import generate_prescription_pdf

app = FastAPI(title="MediScript AI API", description="AI-assisted Prescription Verification System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VerificationResponse(BaseModel):
    status: str
    message: str
    quality_report: dict
    data: dict
    enhanced_image_base64: str = ""

@app.post("/api/process-prescription", response_model=VerificationResponse)
async def process_prescription(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    contents = await file.read()
    
    # 1. CV Phase: Document Detection & Perspective Warp
    try:
        cropped_img = detect_document(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CV Document Detection failed: {str(e)}")
        
    # 2. CV Phase: Quality Assessment
    quality_report = assess_quality(cropped_img)
    
    # 3. CV Phase: Preprocessing & Segmentation
    enhanced_img = enhance_image(cropped_img)
    regions = segment_regions(enhanced_img)
    
    import base64
    _, buffer = cv2.imencode('.jpg', enhanced_img)
    enhanced_b64 = base64.b64encode(buffer).decode('utf-8')
    
    # 4. OCR Phase (Cascading OQI Implementation)
    ocr_response = process_full_image_ocr(enhanced_img)
    
    if ocr_response.get("branch") == "rejected":
        return VerificationResponse(
            status="error",
            message=f"Image Quality Assessment Failed: {ocr_response.get('reason', 'Too Bright or Blurry')}",
            quality_report=quality_report,
            data={},
            enhanced_image_base64=""
        )
        
    ocr_results = ocr_response.get("results", [])
    
    # 5. Medical Intelligence Phase
    medical_data = process_medical_entities(ocr_results, ocr_response)
    
    return VerificationResponse(
        status="success",
        message="Prescription processed successfully",
        quality_report=quality_report,
        data=medical_data,
        enhanced_image_base64=f"data:image/jpeg;base64,{enhanced_b64}"
    )

@app.post("/api/export-pdf")
async def export_pdf(data: dict):
    # Expects JSON payload with patient_name, doctor_name, medicines array, and optional is_verified flag
    is_verified = bool(data.get("is_verified", False) or data.get("verified", False))
    medicines = data.get("medicines", [])
    clinical_report = data.get("clinical_decision_report")
    
    try:
        pdf_bytes = generate_prescription_pdf(
            patient_name=data.get("patient_name", ""),
            doctor_name=data.get("doctor_name", ""),
            medicines=medicines,
            is_verified=is_verified,
            clinical_report=clinical_report
        )
        filename = "verified_prescription.pdf" if is_verified else "prescription_draft.pdf"
        return Response(content=pdf_bytes, media_type="application/pdf", headers={
            "Content-Disposition": f"attachment; filename={filename}"
        })
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
