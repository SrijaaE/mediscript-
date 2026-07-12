import statistics
from typing import List, Dict, Any

class PrescriptionBlockBuilder:
    """
    Spatial Document Understanding Layer.
    Transforms raw independent OCR text lines into Logical Prescription Blocks
    using dynamic spatial reasoning (median height heuristics).
    """
    
    @staticmethod
    def _get_y_center(bbox) -> float:
        return (bbox[0][1] + bbox[2][1]) / 2.0
        
    @staticmethod
    def _get_height(bbox) -> float:
        return bbox[2][1] - bbox[0][1]
        
    @staticmethod
    def _sort_reading_order(ocr_results: List[Dict[str, Any]], median_height: float) -> List[Dict[str, Any]]:
        """
        Sorts lines top-to-bottom, left-to-right. 
        Accounts for slight vertical jitter in same-line text.
        """
        # Sort by Y first
        sorted_by_y = sorted(ocr_results, key=lambda x: PrescriptionBlockBuilder._get_y_center(x["bounding_box"]))
        
        # Group lines that belong to the same visual row (Y difference < 0.5 * median_height)
        rows = []
        current_row = []
        
        for item in sorted_by_y:
            if not current_row:
                current_row.append(item)
                continue
                
            last_item = current_row[-1]
            y_diff = abs(PrescriptionBlockBuilder._get_y_center(item["bounding_box"]) - PrescriptionBlockBuilder._get_y_center(last_item["bounding_box"]))
            
            if y_diff < (median_height * 0.5):
                current_row.append(item)
            else:
                rows.append(current_row)
                current_row = [item]
                
        if current_row:
            rows.append(current_row)
            
        # Sort each row by X (left-to-right) and flatten
        final_sorted = []
        for row in rows:
            row_sorted_by_x = sorted(row, key=lambda x: x["bounding_box"][0][0])
            final_sorted.extend(row_sorted_by_x)
            
        return final_sorted

    @staticmethod
    def build_blocks(ocr_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not ocr_results:
            return []
            
        import re
        
        # 0. Split OCR lines that merge previous medicine's metadata with the next medicine's name
        # e.g., "0-0-1 Tab Cetirizine" -> "0-0-1", "Tab Cetirizine"
        processed_ocr = []
        for item in ocr_results:
            current_items = [item]
            
            while True:
                # Take the last item we are processing
                current_item = current_items.pop()
                text = current_item.get("text", "")
                
                # Find medicine prefixes that are NOT at the start of the string
                # We use a negative lookbehind for letters instead of \b to handle OCR typos like 'TabOmeprazole'
                # Longer prefixes (Tablet) must come before shorter ones (Tab) because we removed \b
                match = re.search(r'(?<!^)(?<![a-zA-Z])(Tablet|Tab|Capsule|Cap|Syrup|Syp|Injection|Inj|Drops|Drop|Rx|Ointment|Cream|Gel)\.?\s*', text, flags=re.IGNORECASE)
                
                if match and match.start() > 0:
                    # Split the item into two
                    part1_text = text[:match.start()].strip()
                    part2_text = text[match.start():].strip()
                    
                    # Approximate bounding boxes (split horizontally/vertically)
                    bbox = current_item["bounding_box"]
                    width = bbox[1][0] - bbox[0][0]
                    split_ratio = len(part1_text) / (len(text) + 0.001)
                    split_x = bbox[0][0] + (width * split_ratio)
                    
                    item1 = current_item.copy()
                    item1["text"] = part1_text
                    item1["bounding_box"] = [
                        bbox[0], 
                        [split_x, bbox[1][1]], 
                        [split_x, bbox[2][1]], 
                        bbox[3]
                    ]
                    
                    item2 = current_item.copy()
                    item2["text"] = part2_text
                    item2["bounding_box"] = [
                        [split_x, bbox[0][1]], 
                        bbox[1], 
                        bbox[2], 
                        [split_x, bbox[3][1]]
                    ]
                    
                    # We have split it. Put part1 into the final list
                    # And put part2 back into the processing queue to be checked again
                    if part1_text: processed_ocr.append(item1)
                    if part2_text: current_items.append(item2)
                else:
                    # No more splits found in this piece, append it and break
                    processed_ocr.append(current_item)
                    
                if not current_items:
                    break
                
        ocr_results = processed_ocr
        
        # 1. Calculate Median Height for Dynamic Thresholding
        heights = [PrescriptionBlockBuilder._get_height(item["bounding_box"]) for item in ocr_results if "bounding_box" in item]
        if not heights:
            return []
            
        median_height = statistics.median(heights)
        
        # Dynamic Thresholds
        vertical_threshold = median_height * 2.5   # Allow merging if lines are within 2.5 text heights vertically
        horizontal_threshold = median_height * 10  # Max indentation allowed for a block
        
        # 2. Reading Order Reconstruction
        sorted_items = PrescriptionBlockBuilder._sort_reading_order(ocr_results, median_height)
        
        blocks = []
        current_block = None
        block_id_counter = 1
        
        for item in sorted_items:
            bbox = item["bounding_box"]
            if not current_block:
                current_block = {
                    "block_id": block_id_counter,
                    "bounding_box": [list(pt) for pt in bbox], # Deep copy points
                    "lines": [item],
                    "merged_text": item["text"],
                    "confidence": item["ocr_confidence"]
                }
                block_id_counter += 1
                continue
                
            # Current block boundaries
            c_bbox = current_block["bounding_box"]
            block_bottom = c_bbox[2][1]
            block_left = c_bbox[0][0]
            
            # Item boundaries
            item_top = bbox[0][1]
            item_left = bbox[0][0]
            
            v_dist = item_top - block_bottom
            h_dist = abs(item_left - block_left)
            
            # Merge Criteria:
            # 1. Vertical distance is physically plausible (not too far down)
            # 2. Horizontal distance implies it belongs to the same indentation group
            # 3. The new line does NOT explicitly start a new medicine (e.g. Tab, Cap, Rx)
            # Note: Negative v_dist means they are on the same line (handled in reading order)
            import re
            # Any item starting with a prescription prefix forces a new block
            # We don't use a trailing \b so it correctly identifies 'TabOmeprazole' as a new prescription
            is_new_prescription = bool(re.search(r'^\s*(Tablet|Tab|Capsule|Cap|Syrup|Syp|Injection|Inj|Drops|Drop|Rx|Ointment|Cream|Gel)\.?\s*', item["text"], flags=re.IGNORECASE))
                
            if v_dist <= vertical_threshold and h_dist <= horizontal_threshold and not is_new_prescription:
                # Merge into block
                current_block["lines"].append(item)
                current_block["merged_text"] += " " + item["text"]
                
                # Update block confidence (simple average of lines)
                total_conf = sum(l["ocr_confidence"] for l in current_block["lines"])
                current_block["confidence"] = total_conf / len(current_block["lines"])
                
                # Expand bounding box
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
                    "merged_text": item["text"],
                    "confidence": item["ocr_confidence"]
                }
                block_id_counter += 1
                
        if current_block:
            blocks.append(current_block)
            
        return blocks
