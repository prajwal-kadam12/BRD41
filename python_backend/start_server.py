#!/usr/bin/env python3
import subprocess
import sys
import os

def main():
    # Install dependencies if needed
    requirements_file = "requirements.txt"
    
    print("Checking Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
    except subprocess.CalledProcessError:
        print("Failed to install dependencies. Please run: pip install -r requirements.txt")
    
    # Start the voice recorder server
    print("Starting voice transcription server...")
    os.system(f"{sys.executable} voice_recorder.py")

if __name__ == "__main__":
    main()