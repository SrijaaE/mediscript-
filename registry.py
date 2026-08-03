#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.training.cli import cmd_registry, argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MediScript AI Model Registry Launcher")
    parser.add_argument("action", choices=["list", "promote"])
    parser.add_argument("--model_name", default=None)
    args = parser.parse_args()
    cmd_registry(args)
