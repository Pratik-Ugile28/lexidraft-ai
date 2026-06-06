#!/usr/bin/env python3
import getpass
import os

def main():
    key = getpass.getpass("Enter GEMINI_API_KEY (input hidden): ")
    if not key:
        print("No key entered. Aborting.")
        return

    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    env_path = os.path.abspath(env_path)

    # Read existing .env if present
    existing = []
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            existing = f.readlines()

    # Remove any existing GEMINI_API_KEY lines
    existing = [line for line in existing if not line.strip().startswith('GEMINI_API_KEY=')]

    # Ensure directory exists (it should)
    os.makedirs(os.path.dirname(env_path), exist_ok=True)

    # Append new key
    existing.append(f"GEMINI_API_KEY={key}\n")

    with open(env_path, 'w', encoding='utf-8') as f:
        f.writelines(existing)

    print(f"Wrote GEMINI_API_KEY to {env_path}. Do NOT commit this file to source control.")

if __name__ == '__main__':
    main()
