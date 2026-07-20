from pathlib import Path
import json
import numpy as np



def sigmoid(x):
    return 1 / (1 + np.exp(-x))

### This function computes the derivative of sigmoid for the training step later and is used in backpropagation to calculate gradients for weight updates
def sigmoid_derivative(sigmoid_output):
    return sigmoid_output * (1 - sigmoid_output)

### This class defines a simple neural network with one input layer, one hidden layer, and one output layer and keeps all parameters in one place for easy saving and loading. It is used to initialize the model structure and parameters before training.
class SimpleNeuralNetwork:
    ### This constructor initializes the model architecture and creates the weight matrices and bias vectors needed for later training
    def __init__(
        self,
        input_size,
        hidden_size,
        output_size,
        learning_rate=0.1,
        loss_function="mse",
        seed=42
    ):
        np.random.seed(seed)

        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.learning_rate = learning_rate
        self.loss_function = loss_function
        self.seed = seed

        self.weights_input_hidden = np.random.randn(self.input_size, self.hidden_size) * 0.01
        self.bias_hidden = np.zeros((1, self.hidden_size))

        self.weights_hidden_output = np.random.randn(self.hidden_size, self.output_size) * 0.01
        self.bias_output = np.zeros((1, self.output_size))

    ### Performs the forward pass through the network so that the model can later generate predictions from input data. It computes the activations of the hidden layer and the output layer using the sigmoid activation function.
    def forward(self, x):
        self.hidden_input = np.dot(x, self.weights_input_hidden) + self.bias_hidden
        self.hidden_output = sigmoid(self.hidden_input)

        self.output_input = np.dot(self.hidden_output, self.weights_hidden_output) + self.bias_output
        self.output_output = sigmoid(self.output_input)

        return self.output_output

    ### Converts class labels into one-hot encoded vectors
    def one_hot_encode(self, y):
        one_hot = np.zeros((y.shape[0], self.output_size))
        one_hot[np.arange(y.shape[0]), y] = 1
        return one_hot

    ### Computes mean squared error loss
    def compute_loss(self, y_true, y_pred):
        return np.mean((y_true - y_pred) ** 2)

    ### Returns the most likely class index for each input sample
    def predict(self, x):
        output = self.forward(x)
        return np.argmax(output, axis=1)

### Load the project configuration from config.json
def load_config():
    src_dir = Path(__file__).resolve().parent
    config_path = src_dir / "config.json"

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

### Saves the initialized model parameters into an .npz file
def save_model(model, output_path):
    np.savez(
        output_path,
        weights_input_hidden=model.weights_input_hidden,
        bias_hidden=model.bias_hidden,
        weights_hidden_output=model.weights_hidden_output,
        bias_output=model.bias_output,
        input_size=model.input_size,
        hidden_size=model.hidden_size,
        output_size=model.output_size,
        learning_rate=model.learning_rate,
        loss_function=model.loss_function,
        seed=model.seed
    )

### Build the model from config settings and save
def main():
    src_dir = Path(__file__).resolve().parent
    project_root = src_dir.parent

    config = load_config()

    processed_dir = project_root / config["paths"]["processed_data_dir"]
    processed_dir.mkdir(parents=True, exist_ok=True)

    model_config = config["model"]

    model = SimpleNeuralNetwork(
        input_size=model_config["input_size"],
        hidden_size=model_config["hidden_size"],
        output_size=model_config["output_size"],
        learning_rate=model_config["learning_rate"],
        loss_function=model_config["loss_function"],
        seed=model_config["random_seed"]
    )

    model_output_path = processed_dir / model_config["model_file_name"]
    save_model(model, model_output_path)

    print("Model initialized successfully.")
    print(f"Model file saved to: {model_output_path}")
    print(f"Input size: {model.input_size}")
    print(f"Hidden size: {model.hidden_size}")
    print(f"Output size: {model.output_size}")
    print(f"Learning rate: {model.learning_rate}")
    print(f"Loss function: {model.loss_function}")
    print("Weights and biases were initialized and saved.")


if __name__ == "__main__":
    main()