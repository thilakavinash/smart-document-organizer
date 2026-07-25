import requests
import time

BASE_URL = "http://localhost:8000"
ZIP_PATH = r"C:\Users\a\Downloads\utility.zip"

print("Uploading zip... this may take a bit (450MB)")
with open(ZIP_PATH, "rb") as f:
    files = {"files": ("utility.zip", f, "application/zip")}
    resp = requests.post(f"{BASE_URL}/api/upload", files=files, timeout=600)

print("Upload status:", resp.status_code)
print("Upload response:", resp.json())

if resp.status_code != 200:
    print("Upload failed — stopping.")
    exit(1)

data = resp.json()
batch_id = data.get("batch_id")
print(f"\nBatch ID: {batch_id}")
print(f"Files received: {data.get('files_received')}")

print("\nTriggering processing...")
proc_resp = requests.post(f"{BASE_URL}/api/process/{batch_id}", timeout=600)
print("Process kickoff status:", proc_resp.status_code)
print("Process kickoff response:", proc_resp.json())

if proc_resp.status_code != 200:
    print("Processing failed to start — stopping.")
    exit(1)

print("\nPolling job status every 5 seconds...\n")
while True:
    status_resp = requests.get(f"{BASE_URL}/api/job/{batch_id}/status", timeout=30)
    job = status_resp.json()
    print(job)
    state = job.get("status") or job.get("state")
    if state in ("done", "completed", "finished", "failed", "error"):
        print("\nFinal job state:", job)
        break
    time.sleep(5)