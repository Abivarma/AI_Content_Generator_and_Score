import time
import requests
import subprocess
import sys
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/tags"
CHECK_INTERVAL = 3600 # 1 hour

def is_ollama_running():
    try:
        response = requests.get(OLLAMA_URL, timeout=2)
        return response.status_code == 200
    except:
        return False

import os

def run_swarm():
    print(f"[{datetime.now()}] Ollama detected. Starting Swarm...")
    try:
        # Determine Python executable (prefer venv)
        venv_python = os.path.join(os.getcwd(), "venv", "bin", "python3")
        python_exe = venv_python if os.path.exists(venv_python) else sys.executable
        
        # Prepare Environment
        env = os.environ.copy()
        env["PYTHONPATH"] = os.getcwd()
        env["LLM_PROVIDER"] = "ollama"
        env["OLLAMA_MODEL"] = "llama3"
        
        # Run main.py
        subprocess.run([python_exe, "ai_research_swarm/main.py"], check=True, env=env)
        print(f"[{datetime.now()}] Swarm run complete.")
    except subprocess.CalledProcessError as e:
        print(f"[{datetime.now()}] Swarm run failed: {e}")

def main():
    print("Starting Continuous Monitor...")
    print("Waiting for Ollama to be active...")
    
    while True:
        if is_ollama_running():
            run_swarm()
        else:
            print(f"[{datetime.now()}] Ollama not reachable. Retrying in {CHECK_INTERVAL}s...")
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
