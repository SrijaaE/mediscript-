#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.training.cli import cmd_train, argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MediScript AI Training Launcher")
    parser.add_argument("--model", default="paddleocr", choices=["paddleocr", "trocr", "svtr"])
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=5e-4)
    parser.add_argument("--exp_name", default=None)
    args = parser.parse_args()
    cmd_train(args)
