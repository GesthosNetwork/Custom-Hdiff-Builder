import os
import sys
import shutil
import subprocess


SCRIPTS = [
    "src/diff.py",
    "src/delete.py",
    "src/hdiff.py"
]

def run_script(script_path):
    print(f"[RUNNING] {os.path.basename(script_path)}")
    process = subprocess.Popen([sys.executable, script_path],
              stdout=subprocess.PIPE,
              stderr=subprocess.STDOUT,
              text=True)

    for line in process.stdout:
        print(line, end="")

    process.wait()
    if process.returncode != 0:
        print(f"[ERROR] {os.path.basename(script_path)} exited with code {process.returncode}")
        sys.exit(process.returncode)
    else:
        print(f"[DONE] {os.path.basename(script_path)} finished successfully.")

def main():
    for script_path in SCRIPTS:
        if not os.path.exists(script_path):
            print(f"[ERROR] Script not found: {script_path}")
            sys.exit(1)
        run_script(script_path)

    print("\n[FINISHED] All steps completed successfully.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[FATAL] An error occurred: {e}")
    finally:
        for root, dirs, files in os.walk(".", topdown=False):
            for name in dirs:
                if name == "__pycache__":
                    try:
                        shutil.rmtree(os.path.join(root, name))
                    except:
                        pass
    input("\nPress ENTER to exit...")
