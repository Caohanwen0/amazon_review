import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, LSTM, Masking
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import TensorBoard, ModelCheckpoint
from sklearn.preprocessing import MinMaxScaler
from preprocess import get_manager
import datetime, os, logging

BATCH_SIZE = 32

# 设置 PlaidML
os.environ["KERAS_BACKEND"] = "plaidml.keras.backend"

def get_raw_data():
    manager = get_manager()
    star_ratings = []
    helpful_ratings = []
    asins = []
    for merchandise in manager.get_merchandises():
        stars = []
        helpfuls = []
        for review in merchandise.get_reviews():
            stars.append(review.get_info_list('STAR'))
            helpfuls.append(review.get_info_list('HELPFUL'))
        if len(stars) == 0:
            continue
        asins.append(merchandise.get_asin())
        star_ratings.append(stars)
        helpful_ratings.append(helpfuls)
    
    return asins, star_ratings, helpful_ratings

def get_normalize_data(data):
    scaler = MinMaxScaler()
    normalized_data = []
    for seq in data:
        seq = np.array(seq).reshape(-1, 1)
        normalized_seq = scaler.fit_transform(seq).flatten()
        normalized_data.append(normalized_seq)
    return normalized_data

def get_dataset(asins, star_ratings, helpful_ratings, max_length):
    logging.info("get_dataset entry...")
    X, y, weights = [], [], []
    for batch_start in range(0, len(star_ratings), BATCH_SIZE):
        batch_star_ratings = star_ratings[batch_start:batch_start + BATCH_SIZE]
        batch_helpful_ratings = helpful_ratings[batch_start:batch_start + BATCH_SIZE]
        
        for stars, helpfuls in zip(batch_star_ratings, batch_helpful_ratings):
            helpfuls = np.array(helpfuls, dtype=float)
            normalized_helpfuls = tf.keras.activations.softmax(tf.convert_to_tensor(helpfuls, dtype=tf.float32)).numpy()
            weighted_stars = np.array(stars) * normalized_helpfuls
        
            for i in range(1, len(weighted_stars)):
                X.append(np.pad(weighted_stars[:i], (0, max_length - len(weighted_stars[:i])), 'constant'))
                y.append(weighted_stars[i])
                weights.append(np.pad(normalized_helpfuls[:i], (0, max_length - len(normalized_helpfuls[:i])), 'constant'))

        # Convert to numpy arrays and clear lists to free up memory
        X_np = np.array(X)
        y_np = np.array(y)
        weights_np = np.array(weights)
        X, y, weights = [], [], []

    # Return the final dataset (or process it directly in the model)
    # return np.concatenate(final_X), np.concatenate(final_y), np.concatenate(final_weights)
    return X_np, y_np, weights_np  # If processing directly, return only the final batch
 
    # for stars, helpfuls in zip(star_ratings, helpful_ratings):
    #     helpfuls = np.array(helpfuls, dtype=float)
    #     normalized_helpfuls = tf.keras.activations.softmax(tf.convert_to_tensor(helpfuls, dtype=tf.float32)).numpy()
    #     weighted_stars = np.array(stars) * normalized_helpfuls
    #     for i in range(1, len(weighted_stars)):
    #         X.append(np.pad(weighted_stars[:i], (0, max_length-len(weighted_stars[:i])), 'constant'))
    #         y.append(weighted_stars[i])
    #         weights.append(np.pad(normalized_helpfuls[:i], (0, max_length-len(normalized_helpfuls[:i])), 'constant'))
    # logging.info("get_dataset exit...")
    # X = np.array(X).reshape(-1, max_length, 1)
    # y = np.array(y)
    # weights = np.array(weights)
    # logging.info(f"get_dataset exit: X shape: {X.shape}, y shape: {y.shape}, weights shape: {weights.shape}")
    # return X, y, weights

class ReviewModel:
    def __init__(self, input_shape):
        self.model = Sequential([
            Masking(mask_value=0.0, input_shape=input_shape),
            LSTM(64, return_sequences=True),
            LSTM(64),
            Dense(32, activation='relu'),
            Dense(1)
        ])
        self.model.compile(optimizer=Adam(), loss='mse', metrics=['mae'])

def run_counterfactual_analysis(checkpoint_path, X, star_ratings, helpful_ratings, asins, max_length):
    # 加载最好的模型
    best_model = load_model(checkpoint_path)

    original_predictions = best_model.predict(X)

    # 增加一个新的data point
    for hypocritical_star in range(1, 6):
        new_star_ratings = [stars + [hypocritical_star] for stars in star_ratings]
        new_helpful_ratings = [helpfuls + [0] for helpfuls in helpful_ratings]

        new_X, _, _ = get_dataset(asins, new_star_ratings, new_helpful_ratings, max_length)
        new_predictions = best_model.predict(new_X)

        # 计算差异
        differences = new_predictions - original_predictions
        average_difference = np.mean(np.abs(differences))

        print(f"Average difference after adding a hypocritical review with {hypocritical_star} stars: {average_difference}")

def get_max_length(star_ratings):
    return max(len(seq) for seq in star_ratings)

def train(star_ratings, helpful_ratings, asins):
    logging.info("Training entry...")
    max_length = max(len(seq) for seq in star_ratings)  # 计算最大序列长度
    logging.info(f"Max sequence length: {max_length}")
    X, y, weights = get_dataset(asins, star_ratings, helpful_ratings, max_length)
    logging.info("Training Data set loaded")
    review_model = ReviewModel(input_shape=(max_length, 1))
    logging.info("Training Model created")
    review_model.model.summary()
    os.makedirs("training/logs/fit/", exist_ok=True)
    log_dir = "training/logs/fit/" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    tensorboard_callback = TensorBoard(log_dir=log_dir, histogram_freq=1)

    # 添加模型检查点回调，只保存结果最好的模型
    checkpoint_path = "training_checkpoints/best_model.h5"

    model_checkpoint_callback = ModelCheckpoint(
        filepath=checkpoint_path,
        save_weights_only=False,
        save_best_only=True,
        monitor='val_loss',
        mode='min',
        verbose=1
    )

    review_model.model.fit(X, y, sample_weight=weights, epochs=20, batch_size = BATCH_SIZE, validation_split=0.2,
                           callbacks=[tensorboard_callback, model_checkpoint_callback])
    return checkpoint_path, X, y

def main():
    asins, star_ratings, helpful_ratings = get_raw_data()
    logging.info(f"Loaded {len(asins)} merchandises")
    star_ratings = get_normalize_data(star_ratings)
    logging.info("Normalized star ratings")
    max_length = get_max_length(star_ratings)
    logging.info(f"Max sequence length: {max_length}")
    checkpoint_path, X, y = train(star_ratings, helpful_ratings, asins)
    run_counterfactual_analysis(checkpoint_path, X, star_ratings, helpful_ratings, asins, max_length)

if __name__ == '__main__':
    main()
