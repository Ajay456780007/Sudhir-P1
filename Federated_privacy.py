import numpy as np
import pandas as pd
import random
import string

from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split

from keras.models import Sequential
from keras.layers import Dense
from keras.optimizers import Adam
from keras.models import load_model

class Federated_privacy:

    def __init__(self, user_data):
        self.user_data = user_data
        self.real_df = None
        self.fake_df = None
        self.final_df = None
        self.scaler = StandardScaler()

    # ---------------- REAL USERS ----------------
    def real_samples(self):

        real_records = []

        for i in range(len(self.user_data)):
            new_dataset = {
                "device_id": int(self.user_data[i].deviceid),
                "location": self.user_data[i].location,
                "temperature": float(self.user_data[i].amb_temperature),
                "pressure": float(self.user_data[i].amb_pressure),
                "humidity": float(self.user_data[i].relative_amb_humidity),
                "label": 1
            }
            real_records.append(new_dataset)

        self.real_df = pd.DataFrame(real_records)

    # ---------------- FAKE USERS ----------------
    def random_location(self):
        return random.choice(["Zone-A", "Zone-B", "Zone-C", "Unknown", "NA"])

    def fake_samples(self):

        fake_records = []
        num_fake_users = len(self.real_df)

        for _ in range(num_fake_users):
            fake_user = {
                "device_id": random.randint(10000, 99999),
                "location": self.random_location(),
                "temperature": np.random.uniform(60, 120),
                "pressure": np.random.uniform(200, 500),
                "humidity": np.random.uniform(0, 100),
                "label": 0
            }
            fake_records.append(fake_user)

        self.fake_df = pd.DataFrame(fake_records)

    # ---------------- CONCAT ----------------
    def concat_samples(self):

        self.real_samples()
        self.fake_samples()

        self.final_df = pd.concat(
            [self.real_df, self.fake_df],
            axis=0
        ).sample(frac=1).reset_index(drop=True)

        return self.final_df

    # ---------------- ENCODING ----------------
    def label_encoder(self):

        df = self.concat_samples()

        le = LabelEncoder()
        df["location"] = le.fit_transform(df["location"])

        X = df.drop("label", axis=1)
        y = df["label"]

        X = self.scaler.fit_transform(X)

        return X, y

    # ---------------- MODEL ----------------
    def build_model(self, input_dim):

        model = Sequential()
        model.add(Dense(32, activation="relu", input_dim=input_dim))
        model.add(Dense(16, activation="relu"))
        model.add(Dense(1, activation="sigmoid"))

        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss="binary_crossentropy",
            metrics=["accuracy"]
        )

        return model

    # ---------------- FEDERATED TRAINING ----------------
    def train_federated(self, epochs=5, batch_size=16):

        X, y = self.label_encoder()

        # Split into 3 federated clients
        X_splits = np.array_split(X, 3)
        y_splits = np.array_split(y, 3)

        local_models = []
        local_weights = []

        for i in range(3):
            print(f"[🔹] Training local model {i+1}")

            model = self.build_model(X.shape[1])
            model.fit(
                X_splits[i],
                y_splits[i],
                epochs=epochs,
                batch_size=batch_size,
                verbose=0
            )

            local_models.append(model)
            local_weights.append(model.get_weights())

        # ---------------- FEDAVG ----------------
        avg_weights = []

        for weights in zip(*local_weights):
            avg_weights.append(np.mean(weights, axis=0))

        # Global model
        global_model = self.build_model(X.shape[1])
        global_model.set_weights(avg_weights)

        # Save model
        global_model.save("Analysis/federated_global_model.h5")

        print("[✔] Federated Global Model Trained & Saved")

        return global_model

    def Verify_users_FP(self):

        # Load trained federated global model
        model = load_model("Analysis/federated_global_model.h5")

        valid_device_ids = []

        # Same encoders used during training
        le = LabelEncoder()
        scaler = StandardScaler()

        # -------- Prepare dataset from self.user_data --------
        records = []

        for i in range(len(self.user_data)):
            row = {
                "device_id": int(self.user_data[i].deviceid),
                "location": self.user_data[i].location,
                "temperature": float(self.user_data[i].amb_temperature),
                "pressure": float(self.user_data[i].amb_pressure),
                "humidity": float(self.user_data[i].relative_amb_humidity)
            }
            records.append(row)

        df = pd.DataFrame(records)

        # -------- Encode categorical feature --------
        df["location"] = le.fit_transform(df["location"])

        # -------- Scale features --------
        X = scaler.fit_transform(df)

        # -------- Predict --------
        predictions = model.predict(X)

        for i, pred in enumerate(predictions):
            if pred[0] >= 0.5:  # threshold
                valid_device_ids.append(self.user_data[i].deviceid)

        print(f"[✔] Federated Privacy verified {len(valid_device_ids)} users")
        print(f"[✔] Valid Device IDs: {valid_device_ids}")

        return valid_device_ids

