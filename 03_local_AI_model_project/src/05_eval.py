from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt


# This function applies the sigmoid activation.
# It is needed because the model uses sigmoid in all network layers.
def sigmoid(x):
    return 1 / (1 + np.exp(-x))


# This function loads the project configuration.
# It exists so file paths and settings are controlled centrally from config.json.
def load_config():
    src_dir = Path(__file__).resolve().parent
    config_path = src_dir / "config.json"

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


# This function loads the trained model parameters from the .npz archive.
# It exists so the evaluation step can reuse the model created in earlier pipeline stages.
def load_model(model_path):
    model_data = np.load(model_path, allow_pickle=True)

    model = {
        "weights_input_hidden": model_data["weights_input_hidden"],
        "bias_hidden": model_data["bias_hidden"],
        "weights_hidden_output": model_data["weights_hidden_output"],
        "bias_output": model_data["bias_output"],
        "input_size": int(model_data["input_size"]),
        "hidden_size": int(model_data["hidden_size"]),
        "output_size": int(model_data["output_size"]),
        "learning_rate": float(model_data["learning_rate"]),
        "loss_function": str(model_data["loss_function"]) if "loss_function" in model_data.files else "mse",
        "seed": int(model_data["seed"])
    }

    return model


# This function performs forward propagation through the network.
# It exists so the trained model can generate output predictions for the test set.
def forward_propagation(x, model):
    hidden_input = np.dot(x, model["weights_input_hidden"]) + model["bias_hidden"]
    hidden_output = sigmoid(hidden_input)

    output_input = np.dot(hidden_output, model["weights_hidden_output"]) + model["bias_output"]
    output_output = sigmoid(output_input)

    return output_output


# This function converts network outputs into predicted digit labels.
# It exists so the highest output neuron can be used as the final predicted class.
def predict(x, model):
    output = forward_propagation(x, model)
    return np.argmax(output, axis=1)


# This function computes classification accuracy.
# It exists so the model performance on the test set can be summarized numerically.
def compute_accuracy(y_true, y_pred):
    return np.mean(y_true == y_pred)


# This function builds a confusion matrix using only NumPy.
# It exists so classification results can be inspected class by class.
def compute_confusion_matrix(y_true, y_pred, num_classes=10):
    cm = np.zeros((num_classes, num_classes), dtype=int)

    for true_label, pred_label in zip(y_true, y_pred):
        cm[true_label, pred_label] += 1

    return cm


# This function saves a text summary of the evaluation metrics.
# It exists so the most important test results are stored in a simple readable format.
def save_metrics(accuracy, confusion_matrix, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("Model Evaluation Results\n")
        f.write("========================\n")
        f.write(f"Test Accuracy: {accuracy:.4f}\n\n")
        f.write("Confusion Matrix:\n")
        f.write(np.array2string(confusion_matrix))


# This function plots and saves the confusion matrix as a PNG image.
# It exists so the model's strengths and weaknesses across classes become visually understandable.
def plot_confusion_matrix(confusion_matrix, output_path):
    plt.figure(figsize=(8, 8))
    plt.imshow(confusion_matrix, cmap="Blues")
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.colorbar()

    tick_marks = np.arange(10)
    plt.xticks(tick_marks, tick_marks)
    plt.yticks(tick_marks, tick_marks)

    threshold = confusion_matrix.max() / 2
    for i in range(confusion_matrix.shape[0]):
        for j in range(confusion_matrix.shape[1]):
            plt.text(
                j,
                i,
                str(confusion_matrix[i, j]),
                ha="center",
                va="center",
                color="white" if confusion_matrix[i, j] > threshold else "black"
            )

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


# This function plots a few test images together with true and predicted labels.
# It exists so individual correct and incorrect predictions can be inspected visually.
def plot_sample_predictions(x_test, y_test, y_pred, output_path, num_samples=10):
    plt.figure(figsize=(15, 6))

    for i in range(num_samples):
        plt.subplot(2, 5, i + 1)
        image = x_test[i].reshape(28, 28)
        plt.imshow(image, cmap="gray")
        plt.title(f"T: {y_test[i]} | P: {y_pred[i]}")
        plt.axis("off")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


# This function runs the complete evaluation step of the pipeline.
# It exists so the trained model can be tested on unseen test data and the results can be saved.
def main():
    src_dir = Path(__file__).resolve().parent
    project_root = src_dir.parent

    config = load_config()
    processed_dir = project_root / config["paths"]["processed_data_dir"]
    results_dir = project_root / "results"
    plots_dir = results_dir / "plots"
    metrics_dir = results_dir / "metrics"

    plots_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)

    trained_model_file = processed_dir / config["training"]["trained_model_file_name"]

    x_test = np.load(processed_dir / "x_test_flat.npy")
    y_test = np.load(processed_dir / "y_test.npy")
    model = load_model(trained_model_file)

    y_pred = predict(x_test, model)
    accuracy = compute_accuracy(y_test, y_pred)
    confusion_matrix = compute_confusion_matrix(y_test, y_pred)

    save_metrics(accuracy, confusion_matrix, metrics_dir / "evaluation_results.txt")
    plot_confusion_matrix(confusion_matrix, plots_dir / "confusion_matrix.png")
    plot_sample_predictions(x_test, y_test, y_pred, plots_dir / "sample_predictions.png")

    print("Evaluation completed successfully.")
    print(f"Test accuracy: {accuracy:.4f}")
    print(f"Metrics saved to: {metrics_dir / 'evaluation_results.txt'}")
    print(f"Confusion matrix plot saved to: {plots_dir / 'confusion_matrix.png'}")
    print(f"Sample predictions plot saved to: {plots_dir / 'sample_predictions.png'}")


# This block allows the evaluation step to be executed directly by the pipeline.
# It exists so 00_main.py can call this script when evaluation is enabled.
if __name__ == "__main__":
    main()