# for demonstrating purpose
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def draw_bar_plot(titles, values):
    plt.figure(figsize=(12, 6))
    plt.bar(titles, values)
    plt.title('Reviews | Sentiment Distribution')
    plt.show()




draw_bar_plot(['positive','neutral','negative'],[0.6821, 0.2579, 0.06])   