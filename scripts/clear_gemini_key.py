#!/usr/bin/env python3
import os

ENV_PATH = os.path.join(os.path.dirname(__file__), '..', '.env')
ENV_PATH = os.path.abspath(ENV_PATH)

if not os.path.exists(ENV_PATH):
    print(".env not found; nothing to clear.")
    exit(0)

with open(ENV_PATH, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = [line for line in lines if not line.strip().startswith('GEMINI_API_KEY=')]

with open(ENV_PATH, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"Removed GEMINI_API_KEY from {ENV_PATH} (if present).")
