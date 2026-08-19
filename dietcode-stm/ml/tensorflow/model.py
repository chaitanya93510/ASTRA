import tensorflow as tf

def build_risk_classifier(input_dim=4, num_classes=4):
    """
    Builds a simple neural network classifier for conjunction risk.
    Inputs: [miss_distance_km, relative_velocity_km_s, time_to_tca_seconds, analysis_window_seconds]
    Outputs: Softmax over [LOW, MEDIUM, HIGH, CRITICAL]
    """
    model = tf.keras.Sequential([
        tf.keras.layers.InputLayer(input_shape=(input_dim,)),
        tf.keras.layers.Dense(32, activation='relu'),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model
