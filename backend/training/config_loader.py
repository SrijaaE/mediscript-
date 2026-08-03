"""
MediScript AI - Configuration Loader Engine
Loads, parses, merges, and validates YAML configs for experiments, training, datasets, and models.
"""

import os
import json
from typing import Dict, Any, Optional

try:
    import yaml
except ImportError:
    yaml = None


class ConfigLoader:
    """
    Unified configuration loader and parser.
    Merges base, dataset, training, and model-specific configs.
    """

    CONFIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "configs")

    @classmethod
    def load_yaml(cls, filepath: str) -> Dict[str, Any]:
        """Loads a single YAML file or returns dict if YAML unavailable."""
        if not os.path.exists(filepath):
            return {}

        with open(filepath, "r", encoding="utf-8") as f:
            if yaml is not None:
                return yaml.safe_load(f) or {}
            else:
                # Basic fallback parser for simple key-value YAML if PyYAML missing
                data = {}
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and ":" in line:
                        k, v = line.split(":", 1)
                        data[k.strip()] = v.strip().strip('"').strip("'")
                return data

    @classmethod
    def get_full_config(
        cls,
        model_type: str = "paddleocr",
        custom_overrides: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Loads base, dataset, training, and model config files and merges them hierarchically.
        """
        base_cfg = cls.load_yaml(os.path.join(cls.CONFIG_DIR, "base.yaml"))
        ds_cfg = cls.load_yaml(os.path.join(cls.CONFIG_DIR, "dataset.yaml"))
        train_cfg = cls.load_yaml(os.path.join(cls.CONFIG_DIR, "training.yaml"))

        model_cfg_name = f"{model_type.lower()}.yaml"
        model_cfg = cls.load_yaml(os.path.join(cls.CONFIG_DIR, model_cfg_name))

        merged = {}
        merged.update(base_cfg)
        merged.update(ds_cfg)
        merged.update(train_cfg)
        merged["model"] = model_cfg
        merged["model_type"] = model_type.lower()

        if custom_overrides:
            merged.update(custom_overrides)

        return merged

    @classmethod
    def save_config(cls, config: Dict[str, Any], output_path: str):
        """Saves configuration dict as YAML or JSON."""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        if yaml is not None and output_path.endswith((".yaml", ".yml")):
            with open(output_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, default_flow_style=False)
        else:
            json_path = output_path if output_path.endswith(".json") else f"{output_path}.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2)
