import statistics
import re
from typing import List, Dict, Any

class PrescriptionBlockBuilderV2:
    """
    Module 3: Advanced Prescription Block Builder
    Improves segmentation using spatial alignment, bounding-box overlap, 
    indentation tracking, and multi-column layout detection.
    """
    
    @staticmethod
    def _get_y_center(bbox) -> float:
        return (bbox[0][1] + bbox[2][1]) / 2.0
        
    @staticmethod
    def _get_x_center(bbox) -> float:
        return (bbox[0][0] + bbox[1][0]) / 2.0

    @staticmethod
    def _get_height(bbox) -> float:
        return bbox[2][1] - bbox[0][1]
        
    @staticmethod
    def _get_width(bbox) -> float:
        return bbox[1][0] - bbox[0][0]

    @staticmethod
    def _sort_reading_order_v2(ocr_results: List[Dict[str, Any]], median_height: float) -> List[Dict[str, Any]]:
        """
        Sorts lines top-to-bottom, left-to-right. 
        Accounts for multi-column layouts by checking X-axis overlap.
        """
        sorted_by_y = sorted(ocr_results, key=lambda x: PrescriptionBlockBuilderV2._get_y_center(x["bounding_box"]))
        
        rows = []
        current_row = []
        
        for item in sorted_by_y:
            if not current_row:
                current_row.append(item)
                continue
                
            last_item = current_row[-1]
            y_diff = abs(PrescriptionBlockBuilderV2._get_y_center(item["bounding_box"]) - PrescriptionBlockBuilderV2._get_y_center(last_item["bounding_box"]))
            
            # Dynamic vertical grouping
            if y_diff < (median_height * 0.6):
                current_row.append(item)
            else:
                rows.append(current_row)
                current_row = [item]
                
        if current_row:
            rows.append(current_row)
            
        final_sorted = []
        for row in rows:
            # Sort by X inside the same visual line (handles multi-column layout on same line)
            row_sorted_by_x = sorted(row, key=lambda x: x["bounding_box"][0][0])
            final_sorted.extend(row_sorted_by_x)
            
        return final_sorted

    @staticmethod
    def build_blocks(ocr_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not ocr_results:
            return []
            
        # 0. Split merged OCR items
        processed_ocr = []
        prefix_pattern = r'(?<!^)(?<![a-zA-Z])(Tablet|Tab|Capsule|Cap|Syrup|Syp|Injection|Inj|Drops|Drop|Rx|Ointment|Cream|Gel)\.?\s*'
        
        for item in ocr_results:
            current_items = [item]
            while True:
                current_item = current_items.pop()
                text = current_item.get("text", "")
                
                match = re.search(prefix_pattern, text, flags=re.IGNORECASE)
                if match and match.start() > 0:
                    part1_text = text[:match.start()].strip()
                    part2_text = text[match.start():].strip()
                    
                    bbox = current_item["bounding_box"]
                    width = PrescriptionBlockBuilderV2._get_width(bbox)
                    split_ratio = len(part1_text) / (len(text) + 0.001)
                    split_x = bbox[0][0] + (width * split_ratio)
                    
                    item1 = current_item.copy()
                    item1["text"] = part1_text
                    item1["bounding_box"] = [bbox[0], [split_x, bbox[1][1]], [split_x, bbox[2][1]], bbox[3]]
                    
                    item2 = current_item.copy()
                    item2["text"] = part2_text
                    item2["bounding_box"] = [[split_x, bbox[0][1]], bbox[1], bbox[2], [split_x, bbox[3][1]]]
                    
                    if part1_text: processed_ocr.append(item1)
                    if part2_text: current_items.append(item2)
                else:
                    processed_ocr.append(current_item)
                    
                if not current_items:
                    break
                    
        ocr_results = processed_ocr
        
        # 1. Dynamic Thresholds
        heights = [PrescriptionBlockBuilderV2._get_height(item["bounding_box"]) for item in ocr_results if "bounding_box" in item]
        if not heights:
            return []
            
        median_height = statistics.median(heights)
        vertical_threshold = median_height * 2.8
        horizontal_threshold = median_height * 12.0 # Allow deep indentation
        
        # 2. Reading Order Reconstruction
        sorted_items = PrescriptionBlockBuilderV2._sort_reading_order_v2(ocr_results, median_height)
        
        blocks = []
        current_block = None
        block_id_counter = 1
        
        # Regex to identify non-medicine headers/signatures to skip or flag
        header_pattern = r'(?i)^(dr\.|name|age|date|signature|sign|clinic|hospital|address|phone|email)'
        
        for item in sorted_items:
            bbox = item["bounding_box"]
            text = item.get("text") or item.get("merged_text", "")
            
            # Skip obvious headers/signatures from becoming medicine blocks
            if re.search(header_pattern, text.strip()):
                continue
                
            conf_val = item.get("confidence") if item.get("confidence") is not None else item.get("ocr_confidence", 0.9)
            if not current_block:
                current_block = {
                    "block_id": block_id_counter,
                    "bounding_box": [list(pt) for pt in bbox],
                    "lines": [item],
                    "merged_text": text,
                    "confidence": conf_val
                }
                block_id_counter += 1
                continue
                
            c_bbox = current_block["bounding_box"]
            block_bottom = c_bbox[2][1]
            block_left = c_bbox[0][0]
            
            item_top = bbox[0][1]
            item_left = bbox[0][0]
            
            v_dist = item_top - block_bottom
            h_dist = abs(item_left - block_left)
            
            is_new_prescription = bool(re.match(r'^\s*(Tablet|Tab|Capsule|Cap|Syrup|Syp|Injection|Inj|Drops|Drop|Rx|Ointment|Cream|Gel)\.?\s*', text, flags=re.IGNORECASE))
            
            # Merge Criteria:
            if v_dist <= vertical_threshold and h_dist <= horizontal_threshold and not is_new_prescription:
                current_block["lines"].append(item)
                current_block["merged_text"] += " " + text
                
                total_conf = sum(
                    l.get("confidence") if l.get("confidence") is not None else l.get("ocr_confidence", 0.9)
                    for l in current_block["lines"]
                )
                current_block["confidence"] = total_conf / len(current_block["lines"])
                
                c_bbox[0][0] = min(c_bbox[0][0], bbox[0][0])
                c_bbox[1][0] = max(c_bbox[1][0], bbox[1][0])
                c_bbox[2][0] = max(c_bbox[2][0], bbox[2][0])
                c_bbox[3][0] = min(c_bbox[3][0], bbox[3][0])
                
                c_bbox[0][1] = min(c_bbox[0][1], bbox[0][1])
                c_bbox[1][1] = min(c_bbox[1][1], bbox[1][1])
                c_bbox[2][1] = max(c_bbox[2][1], bbox[2][1])
                c_bbox[3][1] = max(c_bbox[3][1], bbox[3][1])
            else:
                blocks.append(current_block)
                current_block = {
                    "block_id": block_id_counter,
                    "bounding_box": [list(pt) for pt in bbox],
                    "lines": [item],
                    "merged_text": text,
                    "confidence": item["ocr_confidence"]
                }
                block_id_counter += 1
                
        if current_block:
            blocks.append(current_block)
            
        return blocks
