import subprocess

if __name__ == "__main__":
    command = ["gunicorn", "-w", "4", "-b", "127.0.0.1:8000", "Resume:app"]
    subprocess.run(command)