from preprocess import *
from chatbot import *
import logging
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import random
manager = get_manager()

def draw_bar_chart(x, y, x_title = None, y_title = None, title = None):
    plt.bar(x, y)
    plt.xlabel(x_title)
    plt.ylabel(y_title)
    plt.title(title)
    plt.show()

def draw_scatter_plot(x, y, x_title = None, y_title = None, title = None, linear_fit = True, jitter = True):
    if jitter:
    # Jitter the data points
        jittered_x = [value + random.uniform(-0.2, 0.2) for value in x]
        jittered_y = [value + random.uniform(-0.2, 0.2) for value in y]

        # Adjust the size and transparency of the dots
        plt.scatter(jittered_x, jittered_y, s=50, alpha=0.6, marker='o')
    else:
        plt.scatter(x, y, s = 20)
    plt.xlabel(x_title)
    plt.ylabel(y_title)
    # adjust the dot size
    plt.rcParams['lines.markersize'] = 0.3
    plt.title(title)
    if linear_fit:
        x = np.array(x).reshape((-1,1))
        y = np.array(y)
        model = LinearRegression().fit(x,y)
        r_sq = model.score(x,y)
        print('coefficient of determination:' + str(r_sq))
        print('intercept:' + str(model.intercept_))
        print('slope:' + str (model.coef_))
        y_pred = model.predict(x)
        plt.plot(x, y_pred, color='red')
    plt.show()
    
def star_to_review_length():
    """Calculate the average star rating of a merchant

    Args:
        merchant_id (int): the id of the merchant

    Returns:
        float: the average star rating of the merchant
    """
    x = []
    y = []
    for asin, merchandise in manager.merchandises.items():
        x.append(merchandise.get_average_star_rating())
        y.append(manager.get_review_length(asin))
    draw_scatter_plot(x, y, x_title = 'Average star rating', y_title = 'Review length', title = 'Average star rating to review length')
      
def star_to_review_num():
    """Calculate the average star rating of a merchant

    Args:
        merchant_id (int): the id of the merchant

    Returns:
        float: the average star rating of the merchant
    """
    x = []
    y = []
    for asin, merchandise in manager.merchandises.items():
        x.append(merchandise.get_average_star_rating())
        y.append(manager.get_review_num(asin))
    draw_scatter_plot(x, y, x_title = 'Average star rating', y_title = 'Number of reviews', title = 'Average star rating to number of reviews')

def star_to_helpful():
    """Calculate the average star rating of a merchant

    Args:
        merchant_id (int): the id of the merchant

    Returns:
        float: the average star rating of the merchant
    """
    x = []
    y = []
    for asin, merchandise in manager.merchandises.items():
        x += [1,2,3,4,5]
        y += manager.get_helpful_list_by_star(asin)
    draw_scatter_plot(x, y, x_title = 'Star Rating', y_title = 'Average Helpfulness', title = 'Star rating to average helpfulness')

def length_to_helpful():
    """Calculate the average star rating of a merchant

    Args:
        merchant_id (int): the id of the merchant

    Returns:
        float: the average star rating of the merchant
    """
    x = []
    y = []
    for asin, merchandise in manager.merchandises.items():
        x += manager.get_review_length_list(asin)
        y += manager.get_helpful_list(asin)
    draw_scatter_plot(x, y, x_title = 'Review Length', y_title = 'Helpfulness', title = 'Review length to helpfulness', linear_fit = False)

def sentiment_to_star():
    '''
      1. Average sentiment analysis score of each merchandise 2 average star of each merchandise
    '''
    with open('processed_data/sentiment_analysis_review.csv') as file:
        csv_reader = csv.reader(file)
        # next(csv_reader)
        x = []
        y = []
        current_star, current_result = [], []   
        current_asin = None
        for row in csv_reader:
            asin, id_review, component, title, star, result = row
            if current_asin != asin:
                if current_asin != None:
                    x.append(np.mean(current_result))
                    y.append(np.mean(current_star))
                current_asin = asin
                current_star, current_result = [], []
    # draw scatter
    draw_scatter_plot(x, y, x_title = 'Average sentiment analysis score', y_title = 'Average star rating', title = 'Average sentiment analysis score to average star rating')

def show_time_series():
    

if __name__ == "__main__":
    pass