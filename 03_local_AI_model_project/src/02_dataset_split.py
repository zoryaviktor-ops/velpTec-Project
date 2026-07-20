from pathlib import Path
import numpy as np
import json

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
CONFIG_PATH = SRC_DIR / "config.json"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    config = load_config()
    processed_dir = PROJECT_ROOT / config["paths"]["processed_data_dir"]
    flatten = config["dataset"]["flatten_for_training"]

    x_train = np.load(processed_dir / "train_images.npy")
    y_train = np.load(processed_dir / "train_labels.npy")
    x_test = np.load(processed_dir / "test_images.npy")
    y_test = np.load(processed_dir / "test_labels.npy")

    print("Loaded train images:", x_train.shape)
    print("Loaded test images:", x_test.shape)

    if flatten:
        x_train_flat = x_train.reshape(x_train.shape[0], -1)
        x_test_flat = x_test.reshape(x_test.shape[0], -1)

        np.save(processed_dir / "x_train_flat.npy", x_train_flat)
        np.save(processed_dir / "x_test_flat.npy", x_test_flat)

        print("Saved flattened training data:", x_train_flat.shape)
        print("Saved flattened test data:", x_test_flat.shape)

    np.save(processed_dir / "y_train.npy", y_train)
    np.save(processed_dir / "y_test.npy", y_test)

    print("Saved label files.")
    print("Data split stage complete.")


if __name__ == "__main__":
    main()