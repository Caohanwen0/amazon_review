# 数据集统计学
import json, os, sys, csv
import matplotlib.pyplot as plt
def filter_out_review_length_less_than_cetain_words(threshold):
    """
    过滤掉评论长度小于指定词数的评论
    :param data: 数据集
    :param threshold: 词数阈值
    :return: 过滤后的数据集
    """
    with open('processed_data/raw_reviews.csv') as f:
        # the csv is formatted as ASIN, review_id, review_content
        reader = csv.reader(f)
        data = list(reader)
    # get review content and visualize how many of them has length less than threshold
    review_content = [row[2] for row in data]
    review_length = [len(review.split()) for review in review_content]
    print('Total reviews:', len(review_length))
    print('Reviews with length less than', threshold, ':', sum([1 for length in review_length if length < threshold]))
    # filter out reviews with length less than threshold
    data = [row for row in data if len(row[2].split()) >= threshold]
    print('Remaining reviews:', len(data))
    # use pie chart to visualize the distribution of review length
    plt.figure()
    plt.hist(review_length, bins=100)
    plt.xlabel('Review Length')
    plt.ylabel('Number of Reviews')
    plt.title('Distribution of Review Length')
    plt.show()
    
    # 使用饼状图表示我们去除了多少评论
    plt.figure()
    plt.pie([len(data), len(review_content) - len(data)], labels=['Remaining Reviews', 'Filtered Reviews'], autopct='%1.1f%%')
    plt.title('Reviews Filtered by Length')
    plt.show()
    return data


if __name__ == '__main__':
    filter_out_review_length_less_than_cetain_words(5)