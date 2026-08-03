#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.training.cli import cmd_dashboard, argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MediScript AI Research Dashboard Launcher")
    args = parser.parse_args()
    cmd_dashboard(args)
