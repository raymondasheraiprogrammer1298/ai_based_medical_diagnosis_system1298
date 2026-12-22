import os
import joblib
import numpy as np 
import pandas as pd
import tensorflow as tf 
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, classification_report

# Ensure reproducibility
tf.random.set_seed(42)
np.random.seed(42)

def build_clinical_nn(input_dim: int) -> tf.keras.Model:
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(input_dim,)),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(32, activation="relu"),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(1, activation="sigmoid")
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss='binary_crossentropy',
        metrics=[
            "accuracy",
            tf.keras.metrics.AUC(name="auc"),
            tf.keras.metrics.Recall(name="recall")
        ]
    )
    return model

def train():
    # Load clinical diagnostic dataset (replace with pd.read_csv("data/clinical.csv") later)
    raw = load_breast_cancer(as_frame=True)
    df = raw.frame

    # Invert target so 1 = High Clinical Risk (Malignant), 0 = Low Risk (Benign)
    X = df.drop(columns=["target"])
    y = (df["target"] == 0).astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = build_clinical_nn(X_train_scaled.shape[1])

    early_stop = tf.keras.callbacks.EarlyStopping(
        monitor="val_auc", mode="max", patience=10, restore_best_weights=True
    )

    print("Training TensorFlow Clinical Risk Model...")
    model.fit(
        X_train_scaled, y_train,
        validation_split=0.2,
        epochs=80,
        batch_size=32,
        callbacks=[early_stop],
        verbose=1
    )

    # Evaluate clinical performance
    y_prob = model.predict(X_test_scaled).ravel()
    y_pred = (y_prob >= 0.5).astype(int)

    print("\n=== Clinical Test Evaluation ===")
    print(classification_report(y_test, y_pred, target_names=["Low Risk", "High Risk"]))
    print(f"Test ROC-AUC: {roc_auc_score(y_test, y_prob):.4f}")

    # Save Keras model + preprocessing metadata
    os.makedirs("backend/models", exist_ok=True)
    model.save("backend/models/clinical_risk_model.keras")
    joblib.dump({
        "scaler": scaler,
        "feature_names": list(X.columns),
        "feature_medians": X_train.median().to_dict()
    }, "backend/models/preprocessor.joblib")

    print("\nSaved TensorFlow model to backend/models/clinical_risk_model.keras")

if __name__ == "__main__":
    train()
