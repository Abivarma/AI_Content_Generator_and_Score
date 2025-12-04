import schedule
import time
import subprocess
import os
import sys

def job():
    print("Running scheduled swarm job...")
    # Run the swarm in autonomous mode (no arguments)
    # We use the same python interpreter as this script
    python_executable = sys.executable
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py")
    
    try:
        subprocess.run([python_executable, script_path], check=True)
        print("Job completed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Job failed: {e}")

def main():
    print("Scheduler started. Will run daily at 10:00 AM.")
    
    # Schedule the job
    schedule.every().day.at("10:00").do(job)
    
    # Also run once immediately for verification if requested, 
    # but standard behavior is to wait.
    # For testing purposes, we can uncomment:
    # job()
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main()
