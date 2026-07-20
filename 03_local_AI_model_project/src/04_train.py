from pathlib import Path
import json
import numpy as np


### Applies the sigmoid activation
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

### Calculatoin of the derivative of the sigmoid output for the backpropagation later
def sigmoid_derivative(sigmoid_output):
    return sigmoid_output * (1 - sigmoid_output)

### Load the central project config
def load_config():
    src_dir = Path(__file__).resolve().parent
    config_path = src_dir / "config.json"

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

### Load the initialized model parameters from model created in 03_models.py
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
        "loss_function": str(model_data["loss_function"]),
        "seed": int(model_data["seed"])
    }
    return model

### Saves the trained model parameters after learning for later use in the pipeline
def save_model(model, output_path):
    np.savez(
        output_path,
        weights_input_hidden=model["weights_input_hidden"],
        bias_hidden=model["bias_hidden"],
        weights_hidden_output=model["weights_hidden_output"],
        bias_output=model["bias_output"],
        input_size=model["input_size"],
        hidden_size=model["hidden_size"],
        output_size=model["output_size"],
        learning_rate=model["learning_rate"],
        loss_function=model["loss_function"],
        seed=model["seed"]
    )

### Convert integer labels into one-hot encoded target vectors because the output layer of the neural network has one neuron per class.
def one_hot_encode(y, output_size):
    one_hot = np.zeros((y.shape[0], output_size))
    one_hot[np.arange(y.shape[0]), y] = 1
    return one_hot

### Applies forward propagation through the full network to compute the hidden activations and final predictions for the current input batch.
def forward_propagation(x, model):
    hidden_input = np.dot(x, model["weights_input_hidden"]) + model["bias_hidden"]
    hidden_output = sigmoid(hidden_input)

    output_input = np.dot(hidden_output, model["weights_hidden_output"]) + model["bias_output"]
    output_output = sigmoid(output_input)

    cache = {
        "x": x,
        "hidden_input": hidden_input,
        "hidden_output": hidden_output,
        "output_input": output_input,
        "output_output": output_output
    }
    return output_output, cache

### Computation of the loss value for the current predictions to measure error throughout epocjs
def compute_loss(y_true, y_pred):
    return np.mean((y_true - y_pred) ** 2)

### Applies backpropagation and updates all weights and biases. Calculates the gradients of the loss with respect to each parameter and adjusts them in the direction that reduces the loss.
def backpropagation(y_true, model, cache):
    x = cache["x"]
    hidden_output = cache["hidden_output"]
    output_output = cache["output_output"]

    learning_rate = model["learning_rate"]
    n_samples = y_true.shape[0]

    output_error = output_output - y_true
    output_delta = output_error * sigmoid_derivative(output_output)

    hidden_error = np.dot(output_delta, model["weights_hidden_output"].T)
    hidden_delta = hidden_error * sigmoid_derivative(hidden_output)

    grad_weights_hidden_output = np.dot(hidden_output.T, output_delta) / n_samples
    grad_bias_output = np.sum(output_delta, axis=0, keepdims=True) / n_samples

    grad_weights_input_hidden = np.dot(x.T, hidden_delta) / n_samples
    grad_bias_hidden = np.sum(hidden_delta, axis=0, keepdims=True) / n_samples

    model["weights_hidden_output"] -= learning_rate * grad_weights_hidden_output
    model["bias_output"] -= learning_rate * grad_bias_output
    model["weights_input_hidden"] -= learning_rate * grad_weights_input_hidden
    model["bias_hidden"] -= learning_rate * grad_bias_hidden

    return model

### Select either the full training set or a smaller portions
def prepare_training_data(x_train, y_train, config):
    training_config = config["training"]

    if training_config["use_subset"]:
        subset_size = training_config["subset_size"]
        x_train = x_train[:subset_size]
        y_train = y_train[:subset_size]

    return x_train, y_train

### Runs the training loop for a defined number of epochs
def train_model(x_train, y_train, model, epochs):
    y_train_encoded = one_hot_encode(y_train, model["output_size"])
    loss_history = []

    for epoch in range(epochs):
        predictions, cache = forward_propagation(x_train, model)
        loss = compute_loss(y_train_encoded, predictions)
        loss_history.append(loss)

        model = backpropagation(y_train_encoded, model, cache)

        print(f"Epoch {epoch + 1}/{epochs} - Loss: {loss:.6f}")

    return model, loss_history

def main():
    src_dir = Path(__file__).resolve().parent
    project_root = src_dir.parent

    config = load_config()
    processed_dir = project_root / config["paths"]["processed_data_dir"]

    model_file_name = config["model"]["model_file_name"]
    trained_model_file_name = config["training"]["trained_model_file_name"]
    epochs = config["training"]["epochs"]

    x_train = np.load(processed_dir / "x_train_flat.npy")
    y_train = np.load(processed_dir / "y_train.npy")

    x_train, y_train = prepare_training_data(x_train, y_train, config)

    model = load_model(processed_dir / model_file_name)
    model, loss_history = train_model(x_train, y_train, model, epochs)

    save_model(model, processed_dir / trained_model_file_name)
    np.save(processed_dir / "loss_history.npy", np.array(loss_history))

    print("Training completed successfully.")
    print(f"Trained model saved to: {processed_dir / trained_model_file_name}")
    print(f"Loss history saved to: {processed_dir / 'loss_history.npy'}")

if __name__ == "__main__":
    main()