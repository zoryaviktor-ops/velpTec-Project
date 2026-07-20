import json
import subprocess
from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SRC_DIR / "config.json"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def run_script(script_name):
    script_path = SRC_DIR / script_name

    print(f"\n--- Starting module: {script_name} ---")
    try:
        subprocess.run([sys.executable, str(script_path)], check=True, cwd=SRC_DIR)
        print(f"--- Successfully completed: {script_name} ---")
    except subprocess.CalledProcessError:
        print(f"--- ERROR while executing: {script_name} ---")
        raise

def main():
    config = load_config()

    print("Pipeline execution started.")

    if config.get("run_data_prep", False):
        run_script("01_data_prep.py")
    if config.get("run_dataset_split", False):
        run_script("02_dataset_split.py")
    if config.get("run_model_build", False):
        run_script("03_model.py")
    if config.get("run_training", False):
        run_script("04_train.py")
    if config.get("run_evaluation", False):
        run_script("05_eval.py")

    print("\nPipeline finished successfully.")

if __name__ == "__main__":
    main()