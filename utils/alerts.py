def determine_overall_status(image_status, has_vibration_anomaly):
    """
    Combines results from image and vibration to determine the final alert level.
    Now includes explanations and UI icons for a premium feel.
    
    Returns:
        status (str): CRITICAL, WARNING, or SAFE
        message (str): Detailed explanation of WHY the alert was triggered.
        color (str): Hex color code for the UI
        icon (str): Emoji icon representing the status
    """
    if image_status == "FAULT" and has_vibration_anomaly:
        return (
            "CRITICAL", 
            "Multiple anomalies detected! Visual crack identified AND abnormal vibration spikes detected. Immediate inspection required.",
            "#ff4b4b", # Red
            "🔴"
        )
    elif image_status == "FAULT":
        return (
            "CRITICAL",
            "Critical warning! Track crack detected in image inspection. Dispatch team immediately.",
            "#ff4b4b", # Red
            "🔴"
        )
    elif has_vibration_anomaly:
        return (
            "WARNING",
            "Caution! Abnormal vibration spike detected. Schedule track line inspection.",
            "#ffa500", # Orange
            "🟠"
        )
    else:
        return (
            "SAFE",
            "Track is clear. No visual cracks or vibration anomalies detected.",
            "#00cc66", # Green
            "🟢"
        )
