from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from sklearn.preprocessing import StandardScaler
import numpy as np

class NeuralNetwork:
    def __init__(self, input_shape):
        self.model = Sequential()
        self.model.add(Dense(64, activation='relu', input_shape=(input_shape,)))
        self.model.add(Dropout(0.5))
        self.model.add(Dense(32, activation='relu'))
        self.model.add(Dropout(0.5))
        self.model.add(Dense(1, activation='linear'))  # For regression output

        self.model.compile(optimizer='adam', loss='mean_squared_error')

    def train(self, X_train, y_train, epochs=100, batch_size=32):
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        self.model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size)

    def predict(self, X):
        scaler = StandardScaler()
        X = scaler.fit_transform(X)
        return self.model.predict(X)

    def evaluate(self, X_test, y_test):
        scaler = StandardScaler()
        X_test = scaler.fit_transform(X_test)
        return self.model.evaluate(X_test, y_test)