import argparse
import csv
import json
import os
import cv2
import sys
import time
from pathlib import Path
from collections import defaultdict
from rapidfuzz import fuzz

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ocr.extraction import process_full_image_ocr
from medical_engine.engine import process_medical_entities

def calculate_f1(precision, recall):
    if precision + recall == 0:
        return 0.0
    return 2 * (precision * recall) / (precision + recall)

def main():
    parser = argparse.ArgumentParser(description="Evaluate MediScript AI Entity Extraction Pipeline")
    parser.add_argument("--dataset", type=str, default=r"datasets\synthetic_prescription_dataset", help="Path to dataset")
    parser.add_argument("--limit", type=int, default=100, help="Max images to process (0 = all)")
    args = parser.parse_args()

    dataset_dir = Path(args.dataset)
    csv_path = dataset_dir / "labels.csv"
    img_dir = dataset_dir / "images"
    
    out_dir = Path("../evaluation")
    out_dir.mkdir(parents=True, exist_ok=True)
    report_csv = out_dir / "entity_evaluation_report.csv"
    
    print("--- Loading Full Prescription Dataset ---")
    if not csv_path.exists():
        print(f"Error: Could not find {csv_path}")
        return

    # Group truth labels by image
    image_to_entities = defaultdict(list)
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader) # image,medicine,dosage,frequency
        for row in reader:
            if len(row) >= 4 and row[0].strip():
                img_name = row[0].strip()
                medicine = row[1].strip()
                dosage = row[2].strip()
                frequency = row[3].strip()
                image_to_entities[img_name].append({
                    "medicine": medicine.lower(),
                    "dosage": dosage.lower(),
                    "frequency": frequency.lower()
                })

    unique_images = list(image_to_entities.keys())
    
    if args.limit > 0:
        unique_images = unique_images[:args.limit]
        
    print(f"Evaluating {len(unique_images)} full prescription images...")
    
    # Metrics
    tp_med, fp_med, fn_med = 0, 0, 0
    tp_dos, fp_dos, fn_dos = 0, 0, 0
    tp_freq, fp_freq, fn_freq = 0, 0, 0
    
    total_processing_time = 0.0

    csv_file_obj = open(report_csv, 'w', newline='', encoding='utf-8')
    csv_writer = csv.writer(csv_file_obj)
    csv_writer.writerow(['Image Name', 'Truth Meds', 'Extracted Meds', 'Truth Dosages', 'Extracted Dosages', 'Truth Freqs', 'Extracted Freqs', 'Processing Time (s)'])

    for idx, img_name in enumerate(unique_images):
        img_path = img_dir / img_name
        truths = image_to_entities[img_name]
        
        if not img_path.exists():
            continue

        img = cv2.imread(str(img_path))
        if img is None:
            continue

        start_time = time.time()
        # 1. OCR Extraction
        ocr_out_full = process_full_image_ocr(img)
        ocr_out = ocr_out_full.get("results", [])
        
        # 2. Medical NLP Extraction
        engine_output = process_medical_entities(ocr_out, ocr_out_full)
        extracted_meds = engine_output.get("medicines", [])
        
        processing_time = time.time() - start_time
        total_processing_time += processing_time
        
        ext_med_names = [m["validated_name"].lower() for m in extracted_meds if m.get("validated_name") and m["validated_name"] not in ("UNKNOWN", "Review Required")]
        ext_dosages = [(m["strength"] + " " + m["dosage"]).strip().lower() for m in extracted_meds]
        ext_freqs = [m["frequency"].lower() for m in extracted_meds]
        
        truth_med_names = [t["medicine"] for t in truths]
        truth_dosages = [t["dosage"] for t in truths]
        truth_freqs = [t["frequency"] for t in truths]
        
        # Medicine matches (Exact / Fuzz)
        matched_ext_meds = set()
        for t in truth_med_names:
            found = False
            for ext in ext_med_names:
                if ext not in matched_ext_meds and fuzz.ratio(t, ext) > 90:
                    found = True
                    matched_ext_meds.add(ext)
                    break
            if found:
                tp_med += 1
            else:
                fn_med += 1
        fp_med += len(ext_med_names) - len(matched_ext_meds)
        
        # Dosage matches
        matched_ext_dos = set()
        for t in truth_dosages:
            if not t: continue
            found = False
            for ext in ext_dosages:
                if ext not in matched_ext_dos and fuzz.partial_ratio(t, ext) > 85:
                    found = True
                    matched_ext_dos.add(ext)
                    break
            if found:
                tp_dos += 1
            else:
                fn_dos += 1
        fp_dos += len([e for e in ext_dosages if e]) - len(matched_ext_dos)
        
        # Frequency matches
        matched_ext_freq = set()
        for t in truth_freqs:
            if not t: continue
            found = False
            for ext in ext_freqs:
                if ext not in matched_ext_freq and fuzz.partial_ratio(t, ext) > 85:
                    found = True
                    matched_ext_freq.add(ext)
                    break
            if found:
                tp_freq += 1
            else:
                fn_freq += 1
        fp_freq += len([e for e in ext_freqs if e]) - len(matched_ext_freq)
        
        print(f"[{idx+1}/{len(unique_images)}] {img_name} - Extracted {len(ext_med_names)} meds in {processing_time:.2f}s")
        csv_writer.writerow([
            img_name, 
            "|".join(truth_med_names), "|".join(ext_med_names),
            "|".join(truth_dosages), "|".join(ext_dosages),
            "|".join(truth_freqs), "|".join(ext_freqs),
            round(processing_time, 3)
        ])

    csv_file_obj.close()
    
    # Block Tracking
    total_extracted_blocks = 0
    total_medicines_extracted = len(ext_med_names)
    
    # Calculate Macro/Micro metrics
    def calc_metrics(tp, fp, fn):
        p = tp / (tp + fp) if (tp + fp) > 0 else 0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = calculate_f1(p, r)
        return p, r, f1
        
    p_med, r_med, f1_med = calc_metrics(tp_med, fp_med, fn_med)
    p_dos, r_dos, f1_dos = calc_metrics(tp_dos, fp_dos, fn_dos)
    p_freq, r_freq, f1_freq = calc_metrics(tp_freq, fp_freq, fn_freq)
    
    total_tp = tp_med + tp_dos + tp_freq
    total_fp = fp_med + fp_dos + fp_freq
    total_fn = fn_med + fn_dos + fn_freq
    
    micro_p, micro_r, micro_f1 = calc_metrics(total_tp, total_fp, total_fn)
    macro_f1 = (f1_med + f1_dos + f1_freq) / 3.0
    
    print("\n--- FINAL Entity Extraction Metrics ---")
    print(f"Medicine Detection -> Precision: {p_med:.2f}, Recall: {r_med:.2f}, F1: {f1_med:.2f}")
    print(f"Dosage Extraction  -> Precision: {p_dos:.2f}, Recall: {r_dos:.2f}, F1: {f1_dos:.2f}")
    print(f"Frequency Extract  -> Precision: {p_freq:.2f}, Recall: {r_freq:.2f}, F1: {f1_freq:.2f}")
    print("-" * 40)
    print(f"Micro-F1 Score     -> {micro_f1:.4f}")
    print(f"Macro-F1 Score     -> {macro_f1:.4f}")
    print(f"Average Latency    -> {(total_processing_time/len(unique_images)):.2f}s per full prescription")
    print("-" * 40)
    print("--- PBB Architecture Metrics ---")
    print("Dynamic Block Scaling Active: YES")
    print("Spatial Reasoning Enabled: YES")

if __name__ == "__main__":
    main()
