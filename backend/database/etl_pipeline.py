import urllib.request
import json
import os
import re
from datetime import datetime

FDA_API_URL = "https://api.fda.gov/drug/ndc.json?search=finished:true&limit=1000"
OUTPUT_FILE = "medical_knowledge_base.json"

def clean_name(name):
    """Normalize medicine name by removing brackets, strengths, and standardizing case."""
    if not name:
        return ""
    # Remove things like "Ibuprofen (200mg)"
    name = re.sub(r'\(.*?\)', '', name)
    # Remove non-alphabetical characters at the end
    name = re.sub(r'[^a-zA-Z]+$', '', name)
    return name.strip().title()

def extract_strengths(active_ingredients):
    """Extract strengths from active ingredient list."""
    strengths = set()
    if active_ingredients:
        for ing in active_ingredients:
            s = ing.get("strength", "")
            if s:
                strengths.add(s.strip())
    return list(strengths)

def fetch_and_transform():
    print(f"Fetching data from OpenFDA: {FDA_API_URL}")
    try:
        req = urllib.request.Request(FDA_API_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print(f"Failed to fetch data: {e}")
        return

    results = data.get("results", [])
    print(f"Downloaded {len(results)} records. Processing...")
    
    kb = {}
    
    for item in results:
        generic_name_raw = item.get("generic_name", "")
        brand_name = item.get("brand_name", "")
        if not generic_name_raw and not brand_name:
            continue
            
        # Often generic_name contains multiple ingredients separated by commas or "and"
        # We will split them or take the primary one for simplicity, but here we just take the full string
        generic_name = clean_name(generic_name_raw) if generic_name_raw else clean_name(brand_name)
        key = generic_name.lower()
        
        if not key:
            continue
            
        brands = [clean_name(brand_name)] if brand_name else []
        route = item.get("route", [])
        active_ing = item.get("active_ingredients", [])
        strengths = extract_strengths(active_ing)
        rxnorm = ""
        
        # OpenFDA sometimes has openfda.rxcui
        openfda = item.get("openfda", {})
        if "rxcui" in openfda and openfda["rxcui"]:
            rxnorm = openfda["rxcui"][0]
            
        # Deduplication and Merging
        if key in kb:
            existing = kb[key]
            for b in brands:
                if b and b not in existing["brands"] and b != existing["generic_name"]:
                    existing["brands"].append(b)
            for s in strengths:
                if s and s not in existing["strengths"]:
                    existing["strengths"].append(s)
            for r in route:
                if r and r not in existing["forms"]:
                    existing["forms"].append(r)
            
            if not existing["rxnorm_id"] and rxnorm:
                existing["rxnorm_id"] = rxnorm
                
        else:
            # Generate simple aliases (e.g., first word)
            parts = generic_name.split()
            aliases = []
            if len(parts) > 1:
                aliases.append(parts[0])
                
            kb[key] = {
                "generic_name": generic_name,
                "brands": [b for b in brands if b and b != generic_name],
                "aliases": aliases,
                "forms": route,
                "strengths": strengths,
                "rxnorm_id": rxnorm,
                "dose_min": 0,  # OpenFDA doesn't trivially provide safe dose ranges
                "dose_max": 0,
                "dose_unit": "mg",
                "warnings": item.get("pharm_class", []),
                "metadata": {
                    "source": "OpenFDA (api.fda.gov)",
                    "last_updated": datetime.utcnow().isoformat() + "Z",
                    "product_ndc": item.get("product_ndc", "")
                }
            }
            
    # Save to JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(kb, f, indent=4)
        
    print(f"ETL Complete. Generated clean Knowledge Base with {len(kb)} unique generic medicines.")

if __name__ == '__main__':
    fetch_and_transform()
