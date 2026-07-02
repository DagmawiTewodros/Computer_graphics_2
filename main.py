#!/usr/bin/env python3
"""
main.py — entry point
Run with:  python3 main.py
All files must be in the same directory as this script.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import run

if __name__ == "__main__":
    run()
