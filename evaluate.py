#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.training.cli import cmd_evaluate, argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MediScript AI Evaluation Launcher")
    parser.add_argument("--model", default="paddleocr")
    args = parser.parse_args()
    cmd_evaluate(args)
