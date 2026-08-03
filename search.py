#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.training.dataset import DatasetConfig, split_dataset
from backend.training.hyperparameter_search import HyperparameterSearch

if __name__ == "__main__":
    print("=== Launching Hyperparameter Search ===")
    dataset_dir = "datasets/synthetic_prescription_dataset"
    if os.path.exists(dataset_dir):
        config = DatasetConfig(dataset_dir=dataset_dir)
        train_ds, val_ds, _ = split_dataset(config)
        searcher = HyperparameterSearch(train_ds, val_ds)

        grid = {
            "learning_rate": [1e-4, 5e-4],
            "optimizer_name": ["adamw"],
            "batch_size": [8, 16]
        }
        res = searcher.grid_search(grid, max_trials=2, epochs_per_trial=1)
        print(f"=== Search Completed. Best Config: {res['best_config']} (Val CER: {res['best_val_cer']}) ===")
