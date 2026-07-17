import csv
import json
import os
import cv2
import sys
import time
from pathlib import Path
from collections import defaultdict

# Force UTF-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ocr.extraction import process_full_image_ocr
from medical_engine.validation import validate_and_normalize_medicine
from rapidfuzz import fuzz

def main():
    dataset_dir = Path(r"datasets\synthetic_prescription_dataset")
    csv_path = dataset_dir / "labels.csv"
    img_dir = dataset_dir / "images"
    
    out_dir = Path("../evaluation")
    out_dir.mkdir(parents=True, exist_ok=True)
    report_csv = out_dir / "evaluation_report_synthetic.csv"
    
    print("--- Loading Synthetic Dataset ---")
    if not csv_path.exists():
        print(f"Error: Could not find {csv_path}")
        return

    # Group truth labels by image
    image_to_medicines = defaultdict(list)
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader) # image,medicine,dosage,frequency
        for row in reader:
            if len(row) >= 2 and row[0].strip():
                img_name = row[0].strip()
                medicine = row[1].strip()
                image_to_medicines[img_name].append(medicine)

    unique_images = list(image_to_medicines.keys())
    
    # Process only 100 images for a quick benchmark
    limit = 100
    unique_images = unique_images[:limit]
    
    print(f"Evaluating {len(unique_images)} full prescription images...")
    
    total_ground_truth_meds = 0
    total_correctly_identified_meds = 0
    total_processing_time = 0.0

    csv_file_obj = open(report_csv, 'w', newline='', encoding='utf-8')
    csv_writer = csv.writer(csv_file_obj)
    csv_writer.writerow(['Image Name', 'Ground Truths', 'Validated Extractions', 'Recall (Meds Found/Total)', 'Processing Time (s)'])

    for idx, img_name in enumerate(unique_images):
        img_path = img_dir / img_name
        truths = image_to_medicines[img_name]
        total_ground_truth_meds += len(truths)
        
        if not img_path.exists():
            print(f"[{idx+1}/{limit}] {img_name} - File not found")
            continue

        img = cv2.imread(str(img_path))
        if img is None:
            continue

        start_time = time.time()
        ocr_out_full = process_full_image_ocr(img)
        ocr_out = ocr_out_full.get("results", [])
        
        # Extract and validate all regions
        extracted_medicines = set()
        for region in ocr_out:
            raw_text = region["text"]
            validated_text, validation_conf = validate_and_normalize_medicine(raw_text)
            if validated_text and validated_text != "UNKNOWN":
                extracted_medicines.add(validated_text.lower())
                
        processing_time = time.time() - start_time
        total_processing_time += processing_time
        
        # Calculate how many truth medicines were found
        meds_found = 0
        for t in truths:
            # We canonicalized extracted_medicines to lower case
            # truth could be mixed case, let's compare lower
            # rapidfuzz is used inside validation, so validated_text should exactly match db.
            # However, just to be safe, we check if truth is in the set of validated texts, or close to it
            found = False
            for ext in extracted_medicines:
                if fuzz.ratio(t.lower(), ext) > 90:
                    found = True
                    break
            if found:
                meds_found += 1
                
        total_correctly_identified_meds += meds_found
        
        # Logging progress
        print(f"[{idx+1}/{limit}] {img_name} - Found {meds_found}/{len(truths)} meds in {processing_time:.2f}s")
        csv_writer.writerow([
            img_name, 
            ", ".join(truths), 
            ", ".join(list(extracted_medicines)), 
            f"{meds_found}/{len(truths)}", 
            round(processing_time, 3)
        ])

    csv_file_obj.close()
    
    print("\n--- FINAL Evaluation Summary (Synthetic Data) ---")
    print(f"Images Processed: {len(unique_images)}")
    print(f"Total Ground Truth Medicines: {total_ground_truth_meds}")
    print(f"Total Correctly Identified Medicines: {total_correctly_identified_meds}")
    accuracy = (total_correctly_identified_meds / total_ground_truth_meds) * 100 if total_ground_truth_meds > 0 else 0
    print(f"Prescription Medication Recall: {accuracy:.2f}%")
    print(f"Average Processing Time per Full Prescription: {(total_processing_time/len(unique_images)):.2f}s")

if __name__ == "__main__":
    main()
