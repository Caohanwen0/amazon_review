import openai, os
import time, re, json
from transformers import AutoTokenizer, AutoModelForCausalLM

import os
chatgpt_api = os.getenv("OPENAI_API_KEY")
import ssl
import whisper

def transcribe(video_path, return_text = True):
    model = whisper.load_model("large")
    result = model.transcribe(video_path)
    if return_text:
        return result["text"]
    else:
        return result

# # Example usage
# transcription = transcribe("video/dawkins_christianity.mp3")
# print(transcription)

ssl._create_default_https_context = ssl._create_unverified_context
# run = wandb.init(project='GPT-4 in Python')
# prediction_table = wandb.Table(columns=["prompt", "prompt tokens", "completion", "completion tokens", "model", "total tokens"])
def get_config():
    with open('config.json', 'r') as f:
        config = json.load(f)
    return config

def print_formatted_info(info_msg, info_type = "INFO"):
    print("[{}] {} | {}".format(
                            info_type,
                            time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                            info_msg
                    ))

def get_integer(message):
    '''
    find all integers in message, return a list
    '''
    return [int(s) for s in re.findall(r'\b\d+\b', message)]

def get_float(message):
    '''
    find all floats in message, return a list
    '''
    return [float(s) for s in re.findall(r'-?\d+\.?\d*', message)]

def plot_scatter_dot_size_propotioned(dots, xlabel, ylabel, title, grid = True):
    import matplotlib.pyplot as plt
    import numpy as np
    from collections import Counter
    counts = Counter(tuple(point) for point in dots)

        # Extract the x and y coordinates and the dot counts into separate lists
    x_coords, y_coords, dot_counts = zip(*[(point[0], point[1], count) for point, count in counts.items()])

    # Create a scatter plot
    plt.scatter(x_coords, y_coords, s=np.square(dot_counts), alpha=0.5)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(grid)
    plt.show()


def get_line_number(file_path):
    '''
    Get the number of lines in a file
    '''
    # fi file not exist, return 0
    if not os.path.exists(file_path):
        return 0
    with open(file_path) as file:
        lines = file.readlines()
        return len(lines)
    
def preprocess_training_data():
    '''
    Preprocess training data
    '''
    # Load data
    with open('data.json', 'r') as f:
        data = json.load(f)
    # Preprocess data
    def preprocess_data(data):
        for item in data:
            item['input'] = item['input'].lower()
            item['output'] = item['output'].lower()
        return data
    data = preprocess_data(data)
    # Save data
    with open('data.json', 'w') as f:
        json.dump(data, f)
    return data

from items import Time
def parse_data_time(data_time:str):
    '''
    Parse data time 
    format: 2023-02-24
    '''
    data_time = data_time.split('-')
    return Time(int(data_time[0]), int(data_time[1]), int(data_time[2]))


def calculate_evenness(data):
    '''
    Calculate the evenness of a list of numbers
    '''
    n = len(data)
    if n == 0:
        return 0
    try:
        mean = sum(data) / n
    except: # handle zero division error
        print(data)
    return sum((x - mean) ** 2 for x in data) / n


# 计算方差
def calculate_variance(data):
    '''
    Calculate the variance of a list of numbers
    '''
    n = len(data)
    if n == 0:
        return 0
    mean = sum(data) / n
    return sum((x - mean) ** 2 for x in data) / n