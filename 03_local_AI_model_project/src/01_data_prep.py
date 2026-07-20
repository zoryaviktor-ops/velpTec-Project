from pathlib import Path
from PIL import Image
import numpy as np
import struct
import json


### Loads Config Data for automated batch file runs
SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CONFIG_PATH = SRC_DIR / "config.json"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

config = load_config()
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

### Data is loaded from the MNIST dataset files, which are in a specific binary format. The following functions handle loading and processing the images and labels.
def load_mnist_images(file_path):
    with open(file_path, "rb") as f:
        magic, num_images, rows, cols = struct.unpack(">IIII", f.read(16))
        image_data = np.frombuffer(f.read(), dtype=np.uint8)
        image_data = image_data.reshape(num_images, rows, cols)
    return image_data

### Matches the labels to the corresponding images, ensuring that each image has the correct label associated with it. The labels are also loaded from a binary file format specific to the MNIST dataset.
def load_mnist_labels(file_path):
    with open(file_path, "rb") as f:
        magic, num_labels = struct.unpack(">II", f.read(8))
        label_data = np.frombuffer(f.read(), dtype=np.uint8)
    return label_data

### The following function normalizes the pixel values of the images to a range of 0 to 1, which is a common preprocessing step for training machine learning models. It uses the Pillow library to handle image data and convert it to a NumPy array for further processing.
def normalize_image_with_pillow(image_array):
    pil_img = Image.fromarray(image_array, mode="L")
    normalized_array = np.array(pil_img, dtype=np.float32) / 255.0
    return pil_img, normalized_array

### The process_dataset function takes in the images and labels, processes them by normalizing the images, and saves the processed data to the processed folder. It also allows for optional sampling of the dataset to limit the number of samples processed.
def process_dataset(images, labels, dataset_name, sample_count=None):
    if sample_count is not None:
        images = images[:sample_count]
        labels = labels[:sample_count]

    processed_images = []
    processed_labels = []

    for image_array, label in zip(images, labels):
        pil_img, normalized_array = normalize_image_with_pillow(image_array)

        if pil_img.mode != "L":
            raise ValueError("Image is not in grayscale mode.")
        if pil_img.size != (28, 28):
            raise ValueError(f"Unexpected image size: {pil_img.size}")

        processed_images.append(normalized_array)
        processed_labels.append(label)

    processed_images = np.array(processed_images, dtype=np.float32)
    processed_labels = np.array(processed_labels, dtype=np.uint8)

    np.save(PROCESSED_DIR / f"{dataset_name}_images.npy", processed_images)
    np.save(PROCESSED_DIR / f"{dataset_name}_labels.npy", processed_labels)

    return processed_images, processed_labels

### Loads the training and test images and labels, processes them, and prints out the shapes of the resulting datasets along with the pixel value ranges for both training and test sets.
def main():
    train_images = load_mnist_images(RAW_DIR / "train-images-idx3-ubyte")
    train_labels = load_mnist_labels(RAW_DIR / "train-labels-idx1-ubyte")

    test_images = load_mnist_images(RAW_DIR / "t10k-images-idx3-ubyte")
    test_labels = load_mnist_labels(RAW_DIR / "t10k-labels-idx1-ubyte")

    x_train, y_train = process_dataset(train_images, train_labels, "train")
    x_test, y_test = process_dataset(test_images, test_labels, "test")

    print("Training set:", x_train.shape, y_train.shape)
    print("Test set:", x_test.shape, y_test.shape)
    print("Pixel range train:", x_train.min(), "to", x_train.max())
    print("Pixel range test:", x_test.min(), "to", x_test.max())


if __name__ == "__main__":
    main()