import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt

def generate_sample_vibration_data(n_samples=200):
    """Generates synthetic vibration data with occasional anomalies."""
    # Normal vibration (mean=0, std=1)
    data = np.random.normal(loc=0, scale=1.0, size=n_samples)
    
    # Inject some anomalies (spikes) 
    # For demo purposes, we randomly decide if this dataset has big anomalies
    has_anomalies = np.random.random() < 0.5 # 50% chance to generate anomalous data
    if has_anomalies:
        num_anomalies = int(n_samples * 0.05)
        anomaly_indices = np.random.choice(n_samples, num_anomalies, replace=False)
        data[anomaly_indices] += np.random.choice([5, -5], num_anomalies) * np.random.random(num_anomalies)
        
    return pd.DataFrame({'vibration_amplitude': data})

def analyze_vibration(df):
    """
    Uses Isolation Forest to detect anomalies in vibration data.
    """
    # Initialize Isolation Forest
    clf = IsolationForest(contamination=0.05, random_state=42)
    
    # Fit and predict (-1 for anomaly, 1 for normal)
    df['anomaly'] = clf.fit_predict(df[['vibration_amplitude']])
    
    # Check if there are any significant anomalies
    has_anomaly = (df['anomaly'] == -1).any()
    
    return df, has_anomaly

def plot_vibration_data(df):
    """Plots the vibration data and highlights anomalies."""
    fig, ax = plt.subplots(figsize=(10, 4))
    
    # Plot normal data
    normal_data = df[df['anomaly'] == 1]
    ax.plot(df.index, df['vibration_amplitude'], color='#1f77b4', alpha=0.6, label='Vibration Signal')
    
    # Highlight anomalies
    anomalies = df[df['anomaly'] == -1]
    if not anomalies.empty:
        ax.scatter(anomalies.index, anomalies['vibration_amplitude'], color='red', label='Anomaly Detected', zorder=5)
    
    ax.set_title("Vibration Analysis (Isolation Forest)")
    ax.set_xlabel("Time (samples)")
    ax.set_ylabel("Amplitude")
    ax.legend()
    
    return fig
