import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import joblib
import os

WHO_HEIGHT_FOR_AGE_REFERENCE = {
    6: {"M": {"median": 67.0, "sd": 2.5}, "F": {"median": 65.5, "sd": 2.4}},
    12: {"M": {"median": 75.5, "sd": 3.0}, "F": {"median": 73.5, "sd": 2.9}},
    18: {"M": {"median": 82.0, "sd": 3.2}, "F": {"median": 80.0, "sd": 3.1}},
    24: {"M": {"median": 87.5, "sd": 3.4}, "F": {"median": 85.5, "sd": 3.3}},
    30: {"M": {"median": 92.0, "sd": 3.5}, "F": {"median": 90.0, "sd": 3.4}},
    36: {"M": {"median": 96.0, "sd": 3.6}, "F": {"median": 94.0, "sd": 3.5}},
    42: {"M": {"median": 99.5, "sd": 3.7}, "F": {"median": 97.5, "sd": 3.6}},
    48: {"M": {"median": 102.5, "sd": 3.8}, "F": {"median": 100.5, "sd": 3.7}},
    54: {"M": {"median": 105.0, "sd": 3.9}, "F": {"median": 103.0, "sd": 3.8}},
    60: {"M": {"median": 107.5, "sd": 4.0}, "F": {"median": 105.5, "sd": 3.9}},
}

def get_closest_age_reference(age_months, gender):
    """
    Get WHO reference height for the closest age group.

    Args:
        age_months: Child age in months
        gender: 'M' or 'F'

    Returns:
        Dictionary with 'median' and 'sd' keys
    """
    ages = sorted(WHO_HEIGHT_FOR_AGE_REFERENCE.keys())
    closest_age = min(ages, key=lambda x: abs(x - age_months))
    return WHO_HEIGHT_FOR_AGE_REFERENCE[closest_age].get(gender, WHO_HEIGHT_FOR_AGE_REFERENCE[closest_age]["M"])

def compute_risk_label(height_cm, age_months, gender):
    """
    Compute stunting risk label based on WHO Height-for-Age Z-score.

    Formula (Z-score):
    Z = (height_cm - median_HAZ) / SD

    Risk classification:
    - High risk   : Z < -2.0 (height < median - 2*SD)
    - Medium risk : -2.0 ≤ Z < -1.0 (height between -2 SD and -1 SD)
    - Low risk    : Z ≥ -1.0 (height ≥ median - 1*SD)

    Args:
        height_cm: Child height in cm
        age_months: Child age in months
        gender: 'M' or 'F'

    Returns:
        Risk label: 'High', 'Medium', or 'Low'
    """
    ref = get_closest_age_reference(age_months, gender)
    median = ref["median"]
    sd = ref["sd"]

    z_score = (height_cm - median) / sd

    if z_score < -2.0:
        return "High"
    elif z_score < -1.0:
        return "Medium"
    else:
        return "Low"

def load_real_training_data(filepath=None):
    """
    Load real training dataset from CSV file.

    Args:
        filepath: Path to the CSV file. If None, tries multiple locations.

    Returns:
        DataFrame with features and risk labels
    """
    if filepath is None:
        possible_paths = [
            os.path.join(os.path.dirname(__file__), "dataset", "data_balita.csv"),
            r"C:\Users\LENOVO\Downloads\Project AI V1\data_balita.csv",
            r"C:\Users\LENOVO\documents\tugas_ai\dataset\data_balita.csv"
        ]
        for path in possible_paths:
            if os.path.exists(path):
                filepath = path
                break

    if filepath is None or not os.path.exists(filepath):
        print("Real dataset not found. Generating synthetic data instead.")
        return generate_training_data()

    try:
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip().str.lower()

        df = df.rename(columns={
            'umur (bulan)': 'umur_bulan',
            'jenis kelamin': 'jenis_kelamin',
            'tinggi badan (cm)': 'tinggi_cm',
            'status gizi': 'status_gizi'
        })

        df['jenis_kelamin'] = df['jenis_kelamin'].str.lower().str.strip()
        df['jenis_kelamin'] = df['jenis_kelamin'].apply(
            lambda x: 'M' if x in ['laki-laki', 'l', 'male', 'm'] else 'F'
        )

        df = df.dropna(subset=['umur_bulan', 'tinggi_cm', 'jenis_kelamin'])

        df['umur_bulan'] = pd.to_numeric(df['umur_bulan'], errors='coerce')
        df['tinggi_cm'] = pd.to_numeric(df['tinggi_cm'], errors='coerce')

        df = df.dropna(subset=['umur_bulan', 'tinggi_cm'])

        df = df[(df['umur_bulan'] >= 0) & (df['umur_bulan'] <= 60)]
        df = df[(df['tinggi_cm'] >= 30) & (df['tinggi_cm'] <= 150)]

        df['berat_kg'] = np.random.uniform(2, 20, len(df))

        df['bmi'] = df['berat_kg'] / (df['tinggi_cm'] / 100) ** 2

        status_to_risk = {
            'stunted': 'High',
            'stunting': 'High',
            'tinggi': 'Low',
            'tall': 'Low',
            'normal': 'Low',
            'wasted': 'High',
            'underweight': 'Medium'
        }

        df['risk'] = df.get('status_gizi', '').str.lower().str.strip().map(status_to_risk)
        df['risk'] = df['risk'].fillna(
            df.apply(
                lambda row: compute_risk_label(row['tinggi_cm'], row['umur_bulan'], row['jenis_kelamin']),
                axis=1
            )
        )

        print(f"Loaded {len(df)} real training samples from {filepath}")
        return df

    except Exception as e:
        print(f"Error loading real data: {e}. Generating synthetic data instead.")
        return generate_training_data()

def generate_training_data(n_samples=120999):
    """
    Generate realistic training dataset for stunting risk prediction.

    Args:
        n_samples: Number of samples to generate

    Returns:
        DataFrame with features and risk labels
    """
    np.random.seed(42)

    data = {
        "umur_bulan": np.random.randint(6, 61, n_samples),
        "jenis_kelamin": np.random.choice(["M", "F"], n_samples),
        "tinggi_cm": np.random.uniform(55, 115, n_samples),
        "berat_kg": np.random.uniform(4, 20, n_samples),
    }

    df = pd.DataFrame(data)

    df["bmi"] = df["berat_kg"] / (df["tinggi_cm"] / 100) ** 2

    df["risk"] = df.apply(
        lambda row: compute_risk_label(row["tinggi_cm"], row["umur_bulan"], row["jenis_kelamin"]),
        axis=1
    )

    return df

def train_model(df=None):
    """
    Train Decision Tree model for stunting risk prediction.

    Model Configuration:
    - Criterion: Gini Impurity
      Gini(S) = 1 - Σ (p_i)^2
      where p_i = proportion of class i in node S

    - Split Selection: Information Gain
      IG(S, A) = Gini(S) - Σ (|S_v| / |S|) * Gini(S_v)

    - Weighted Gini After Split:
      Gini_split = (n_left / n_total) * Gini(left) + (n_right / n_total) * Gini(right)

    - Feature Importance:
      FI(f) = Σ (n_node / n_total) * ΔGini_node
      where ΔGini = Gini(parent) - Gini_split(children)

    Args:
        df: Training DataFrame (if None, generates synthetic data)

    Returns:
        Tuple of (model, feature_names, metrics_dict)
    """
    if df is None:
        print("Generating training data...")
        df = generate_training_data()

    print(f"Training data shape: {df.shape}")
    print(f"Risk distribution:\n{df['risk'].value_counts()}")

    X = df[["umur_bulan", "jenis_kelamin", "tinggi_cm", "berat_kg", "bmi"]].copy()
    y = df["risk"].copy()

    X["jenis_kelamin"] = (X["jenis_kelamin"] == "M").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = DecisionTreeClassifier(
        criterion="gini",
        max_depth=8,
        min_samples_split=20,
        min_samples_leaf=10,
        class_weight="balanced",
        random_state=42
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    print("\n=== Model Performance ===")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print("\n=== Classification Report ===")
    print(classification_report(y_test, y_pred))

    metrics = {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "n_samples": len(df),
        "tree_depth": int(model.get_depth()),
        "n_leaves": int(model.get_n_leaves()),
        "class_distribution": df["risk"].value_counts().to_dict()
    }

    feature_names = ["umur_bulan", "jenis_kelamin", "tinggi_cm", "berat_kg", "bmi"]

    return model, feature_names, metrics

def save_model(model, feature_names, metrics, filepath="model.pkl"):
    """
    Save trained model and metadata using joblib.

    Args:
        model: Trained DecisionTreeClassifier
        feature_names: List of feature names
        metrics: Dictionary of model metrics
        filepath: Path to save model file
    """
    model_data = {
        "model": model,
        "feature_names": feature_names,
        "metrics": metrics
    }
    joblib.dump(model_data, filepath)
    print(f"Model saved to {filepath}")

def load_model(filepath="model.pkl"):
    """
    Load trained model and metadata from joblib file.

    Args:
        filepath: Path to model file

    Returns:
        Tuple of (model, feature_names, metrics) or (None, None, None) if not found
    """
    if not os.path.exists(filepath):
        return None, None, None

    model_data = joblib.load(filepath)
    return model_data["model"], model_data["feature_names"], model_data["metrics"]

if __name__ == "__main__":
    df = load_real_training_data()
    model, feature_names, metrics = train_model(df)
    save_model(model, feature_names, metrics)
    print("\nTraining complete!")
