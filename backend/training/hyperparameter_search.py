"""
MediScript AI - Hyperparameter Search Engine
Executes Grid and Random Search optimization across learning rates, optimizers, schedulers, and batch sizes.
"""

import os
import json
import itertools
import random
import time
from typing import Dict, Any, List, Optional
from .trainer import OCRTrainer, TrainingConfig
from .dataset import PrescriptionDataset


class HyperparameterSearch:
    """
    Automated hyperparameter tuning framework.
    """

    def __init__(
        self,
        train_dataset: PrescriptionDataset,
        val_dataset: PrescriptionDataset,
        output_dir: str = "backend/training/search_runs"
    ):
        self.train_dataset = train_dataset
        self.val_dataset = val_dataset
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def grid_search(
        self,
        param_grid: Dict[str, List[Any]],
        max_trials: int = 10,
        epochs_per_trial: int = 2
    ) -> Dict[str, Any]:
        """
        Runs Grid Search over combination space.
        """
        keys = list(param_grid.keys())
        values = list(param_grid.values())
        combinations = list(itertools.product(*values))

        if max_trials and len(combinations) > max_trials:
            combinations = combinations[:max_trials]

        results = []
        best_cer = float("inf")
        best_config = None

        for idx, combo in enumerate(combinations, 1):
            override_params = dict(zip(keys, combo))
            trial_name = f"search_trial_{idx:03d}"

            config = TrainingConfig(
                epochs=epochs_per_trial,
                experiment_name=trial_name,
                checkpoint_dir=self.output_dir,
                **override_params
            )

            trainer = OCRTrainer(config, self.train_dataset, self.val_dataset)
            res = trainer.fit()

            val_cer = res.get("best_cer", 1.0)
            trial_record = {
                "trial_id": trial_name,
                "params": override_params,
                "val_cer": round(val_cer, 4),
                "training_time_sec": round(res.get("total_time_sec", 0.0), 2)
            }
            results.append(trial_record)

            if val_cer < best_cer:
                best_cer = val_cer
                best_config = override_params

        top_10 = sorted(results, key=lambda x: x["val_cer"])[:10]

        summary = {
            "search_type": "grid_search",
            "total_trials": len(results),
            "best_val_cer": round(best_cer, 4),
            "best_config": best_config,
            "top_10_trials": top_10
        }

        output_path = os.path.join(self.output_dir, "search_results.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

        return summary
