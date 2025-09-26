from preprocess import *
from chatbot import * 
import logging
import csv, tqdm
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import openai
from matplotlib.lines import Line2D

# 设置日志级别
logging.getLogger('matplotlib.font_manager').setLevel(logging.WARNING)
logging.getLogger().setLevel(logging.ERROR)

def get_raw_reviews():
    manager = get_manager()
    reviews = []  
    for asin,merchandise in manager.merchandises.items():
        # iterate over all reviews
        for id_review,review in merchandise.reviews.items():
            try:
                id_review = review.info['ID']
                component = review.info["COMPONENT"]
                title = review.info["TITLE"]
                star = review.info["STAR"]
                reviews.append((asin, id_review, component, title, star))
                # print(f'{asin},{review.info["REVIEW_CONTENT"]}')
            except KeyError:    
                logging.debug(f"Failed to get review content for {asin}")
    # dumps into file
    with open('raw_reviews.csv','w') as f:
        csv_writer = csv.writer(f)
        for asin, id_review, component, title, star in reviews:
            csv_writer.writerow([asin, id_review, component, title, star])
    # logging.debug(f"Finished getting raw comments")
    
def get_raw_title():
    manager = get_manager()
    total, no_title = 0, 0
    for asin,merchandise in manager.merchandises.items():
    # iterate over all features
        total += 1 
        try: 
            print(f'{asin},"{merchandise.info["ITEM_TITLE"]}"')
        except:
            no_title += 1
    logging.debug(f"total: {total}, no title: {no_title}") 
    
title_content_category = '''
1. Electronics: This category includes a wide range of electronic devices such as smartphones, tablets, laptops, TVs, cameras, headphones, gaming consoles, smart home devices, and other consumer electronics. \
2. Home & Kitchen: This category consists of products related to home decor, kitchen appliances, cookware, furniture, bedding, home improvement tools, cleaning supplies, and other household items. \
3. Fashion: This category comprises clothing, shoes, handbags, accessories, jewelry, watches, and other fashion-related items for men, women, and children. \
4. Books: Amazon offers a vast collection of books in various genres, including fiction, non-fiction, textbooks, children's books, self-help, biographies, and more. \
5. Health & Personal Care: This category includes products for personal care, wellness, and healthcare, such as vitamins, supplements, skincare products, hair care, oral care, fitness equipment, and medical supplies. \
6. Sports & Outdoors: Here, you can find products related to sports, fitness, and outdoor activities, including sports equipment, workout gear, camping gear, hiking gear, cycling accessories, and more. \
7. Beauty: This category focuses on cosmetics, makeup products, skincare, hair care, grooming products, fragrances, and beauty tools.\
8. Toys & Games: Amazon offers a wide variety of toys, games, puzzles, collectibles, and educational items for children of all ages. \
9. Automotive: This category includes automobile accessories, parts, tools, car care products, and other automotive-related merchandise.\
10. Appliances: Here, you can find large and small appliances, such as refrigerators, washing machines, air conditioners, kitchen appliances, vacuum cleaners, and more. \
11. Office Products: This category encompasses office supplies, stationery, writing instruments, paper products, desk accessories, printers, and other office-related items. \
12. Grocery & Gourmet Food: Amazon provides a selection of grocery items, including beverages, snacks, pantry staples, gourmet food products, and even fresh food in some areas. \
'''
def classify_title(threshhold = 10):
    bot = ChatBot()
    with open('raw_title.csv', 'r') as f:
        csv_reader = csv.reader(f)
        row_list = []
        for row in csv_reader:
            row_list.append(row)
            if len(row_list) >= threshhold:
                # get 10 titles
                titles = [line[1] for line in row_list]
                title_text = ' '.join(titles)  
                print(title_text)
                prompt = f"{title_content_category}Please categorize the following {len(titles)} title into one of these 12 catogories, And reply with the respective number. Your answer should be {len(titles)} intergers in the range of [1,12].Don't explain your reasong.Just answer 10 integers of your answer. Here are the titles: {titles}"
                response = bot.generate_response(prompt)
                print(response)
                row_list = []
                exit(0)
      
def get_line_num(filepath):
    try:
        with open(filepath, 'r') as f:
            return len(f.readlines())   
    except:
        return 0
    
       
def sentiment_analysis_review(line_per_request = 10 ):
    bot  = ChatBot()
    def save_existed_resutls(save_file_dir, step, **kwargs):
        # treat kwargs as a dict
        # save the first file
        with open(f'{save_file_dir}','a', newline = '') as f:
            csv_writer = csv.writer(f)
            # write kwargs into file
            for i in range(len(kwargs['asin_list'])):
                csv_writer.writerow([kwargs['asin_list'][i], kwargs['id_list'][i], kwargs['component_list'][i], kwargs['title_list'][i], kwargs['star_list'][i], kwargs['results'][i]])
        # save results 

    def process_response(response):
        # process response
        try:
            response = response.split(' ')
            response = [int(x) for x in response]
            return response
        except:
            # save all existed results & the point to continue
            print(f"[ERROR]Failed to process response:{response}")
            save_existed_resutls(save_dir, i, asin_list = asin_list, id_list = id_list, component_list = component_list, star_list = star_list, title_list = title_list, results = results)
            raise ValueError
        
    def generate_prompt(titles_, stars_, comment_lists_, separator = "#"):
        # iterate over titles, starts and comments
        conjured_list = []
        for title_, star_, comment_ in zip(titles_, stars_, comment_lists_):
            s  = f'The user left a {star_}/5.0 star with a comment titled "{title_}", and content is "{comment_}".'
            conjured_list.append(s)
        _comment_prompt = separator.join(conjured_list)
        _full_prompt = f"Categorize the following {len(titles_)} comments into three categories: 1. Positive emotion; 2. Neutral emotion; 3. Negative emotion. Do not reply with your reasoning. Only give the integers, separated by blankspace. The comments are given separated by mark '#'. Here are the comments: {_comment_prompt}"
        return _full_prompt
    save_dir = 'processed_data/sentiment_analysis_review.csv'
    start_step = get_line_num(save_dir)
    line_num = get_line_num('processed_data/raw_reviews.csv')
    print(f"[PROCESS]There are {line_num} lines in the file...")
    with open('processed_data/raw_reviews.csv')as file:
        csv_reader = csv.reader(file)
        asin_list, id_list, component_list, star_list, title_list = [], [], [], [], []
        tmp_component_list, tmp_star_list, tmp_title_list = [], [], []
        results = []
        for i, row in tqdm.tqdm(enumerate(csv_reader)):
            if (i < start_step):
                continue
            asin, id_review, component, title, star = row
            
            asin_list.append(asin)
            id_list.append(id_review)
            component_list.append(component)
            star_list.append(star)
            title_list.append(title)
            
            tmp_component_list.append(component)
            tmp_star_list.append(star)
            tmp_title_list.append(title)
            # 
            if (len(title_list) > line_per_request):
                # get 10 titles
                prompt = generate_prompt(title_list, star_list, component_list)
                # print(f"[PROMPT]:{prompt}")
                try:
                    response = bot.generate_response(prompt)
                except openai.error.InvalidRequestError:
                    # if the request happen to be too long
                    # we resend the request by spliting it to half
                    print(f"[ERROR]Request too long, spliting it to half...")
                    first_half_prompt = generate_prompt(title_list[:len(title_list)//2], star_list[:len(star_list)//2], component_list[:len(component_list)//2])
                    second_half_prompt = generate_prompt(title_list[len(title_list)//2:], star_list[len(star_list)//2:], component_list[len(component_list)//2:])
                    response = bot.generate_response(first_half_prompt)
                    response += bot.generate_response(second_half_prompt)
                    
                # print(f"[RESPONSE]:{response}")
                response = process_response(response)
                results += response
                tmp_component_list, tmp_star_list, tmp_title_list = [], [], []
        # dump results into file
        print(f"[PROCESS]Writing results to a file...")
        save_existed_resutls(save_dir, start_step, asin_list = asin_list, id_list = id_list, component_list = component_list, star_list = star_list, title_list = title_list, results = results)
        exit(0)



def cap_review(cap_threshhold = 5):
    '''
    cap_threshhold indicates how many reviews do we assume the user browse before making purchase decision
    '''
    pass
    

'''
REVIEW CONTENT ANALYSIS
'''
    

def load_data(file_path):
    """Load data from a CSV file, skipping invalid rows."""
    data = []
    # read in first line as columns
    with open(file_path, 'r') as f:
        for i, line in enumerate(f):
            if i == 0:
                # the last six columns are the categories
                columns = line.strip().split(',')
                categories = line.strip().split(',')[-6:]
            parts = line.strip().split(',')
            if len(parts) == 8:
                try:
                    parts[2:] = [int(x) for x in parts[2:]]
                    data.append(parts)
                except ValueError:
                    continue
    # columns = ['asin', 'timestamp', 'performance', 'durability', 'ease_of_use', 'value_for_money', 'detailed_features', 'user_scenarios']
    return pd.DataFrame(data, columns=columns), categories

def plot_category_distribution(df, categories):
    """Plot the distribution of values in each category."""
    df[categories].hist(bins=10, figsize=(15, 10), layout=(2, 3))
    plt.suptitle('Distribution of Values in Each Category')
    plt.show()

def plot_category_correlations(df, categories):
    """Plot the correlations between categories."""
    corr = df[categories].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
    plt.title('Correlation Matrix of Categories')
    plt.show()

def plot_pairwise_relationship(df, category1, category2):
    """Plot the relationship between two categories."""
    sns.jointplot(x=category1, y=category2, data=df, kind='scatter', alpha=0.5)
    plt.title(f'Relationship between {category1} and {category2}')
    plt.show()
    
# Visualize the average rating per product
def plot_avg_rating_per_product(df, categories):
    df['average_rating'] = df[categories].mean(axis=1)
    avg_rating_per_product = df.groupby('asin')['average_rating'].mean().reset_index()

    plt.figure(figsize=(12, 6))
    sns.barplot(x='asin', y='average_rating', data=avg_rating_per_product)
    plt.title('Average Rating per Product')
    plt.xticks([], [])  # Remove x-axis labels
    plt.show()
    
    # Visualize the count of reviews per product
def plot_review_count_per_product(df):
    review_count_per_product = df['asin'].value_counts().reset_index()
    review_count_per_product.columns = ['asin', 'review_count']

    plt.figure(figsize=(12, 6))
    sns.barplot(x='asin', y='review_count', data=review_count_per_product)
    plt.title('Count of Reviews per Product')
    plt.xticks([], [])  # Remove x-axis labels
    plt.show()


# Distribution of ratings for each category
def plot_rating_distributions(df, categories):
    plt.figure(figsize=(15, 10))
    for i, category in enumerate(categories, 1):
        plt.subplot(2, 3, i)
        sns.boxplot(y=df[category])
        plt.title(f'Distribution of {category.capitalize()} Ratings')
    plt.tight_layout()
    plt.show()

# Heatmap of correlations among categories
def plot_correlation_heatmap(df, categories):
    corr_matrix = df[categories].corr()
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
    plt.title('Correlation Heatmap of Categories')
    plt.show()

# Top-N products by average rating
def plot_top_n_products_by_avg_rating(df,categories, n=10):
    df['average_rating'] = df[categories].mean(axis=1)
    avg_rating_per_product = df.groupby('asin')['average_rating'].mean().reset_index()
    top_n_products = avg_rating_per_product.nlargest(n, 'average_rating')

    plt.figure(figsize=(12, 6))
    sns.barplot(x='asin', y='average_rating', data=top_n_products)
    plt.title(f'Top {n} Products by Average Rating')
    plt.xticks([], [])  # Remove x-axis labels
    plt.show()

# Trend of reviews over time
def plot_review_trend_over_time(df):
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        reviews_over_time = df.groupby(df['timestamp'].dt.to_period('M')).size().reset_index(name='review_count')
        
        plt.figure(figsize=(12, 6))
        sns.lineplot(x='timestamp', y='review_count', data=reviews_over_time)
        plt.title('Trend of Reviews Over Time')
        plt.xlabel('Time')
        plt.ylabel('Number of Reviews')
        plt.xticks(rotation=45)
        plt.show()
    else:
        print("Timestamp column not found in the data.")

def normalize_time_distribution(df):
    # Assuming df has columns: 'id_review', 'asin', 'attitude', 'satisfaction', etc.
    df['normalized_review_id'] = df.groupby('asin')['id_review'].rank(method='dense')
    return df

def aggregate_ratings_over_time(df):
    normalized_df = normalize_time_distribution(df)
    aggregated_df = normalized_df.groupby('normalized_review_id').mean()
    return aggregated_df

def plot_ratings_over_time_all_products(df, categories):
    aggregated_df = aggregate_ratings_over_time(df)
    
    plt.figure(figsize=(12, 8))
    for category in categories:
        plt.plot(aggregated_df.index, aggregated_df[category], marker='o', label=category)
    
    plt.title('Aggregate Ratings Over Time for All Products')
    plt.xlabel('Normalized Review ID (Time Sequence)')
    plt.ylabel('Average Rating')
    plt.legend()
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.show()

'''
VISUALIZE THE AVERAGE RATING, AVERAGE RANK
'''

def visualize_star_rank_change_with_time(rating_file, rank_file, feature_file):
    from items import Time
# asin,year,month,day,star_5,star_4,star_3,star_2,star_1,star_avg,time
# B09F5FPQLH,2023,1,20,80,13,4,1,2,4.7,2023-01-20 08:28:37.405204

# rank,asin,year,month,day,page_num,order_in_page,time
# 1,B06X9PS779,2023,2,24,1,1,2023-02-24 18:50:15.652468

# asin,year,month,day,feature_num,feature,star,time
# B09F5FPQLH,2023,1,20,1,Noise level,5.0,2023-01-20 08:28:37.405204
# B09F5FPQLH,2023,1,20,2,Timer function,5.0,2023-01-20 08:28:37.405204
    # Load data with error handling
    rating_df = pd.read_csv(rating_file, on_bad_lines='skip')
    rank_df = pd.read_csv(rank_file, on_bad_lines='skip')
    feature_df = pd.read_csv(feature_file, on_bad_lines='skip')
    
    # we set up a dict: {asin: {time: (star, rank, [(feature1, star1), (feature2, star2), ...])}}
    # for each line in rating_df, we update the dict
    asin_dict = {}
    for i in range(len(rating_df)):
        asin = rating_df.iloc[i]['asin']
        year = rating_df.iloc[i]['year']
        month = rating_df.iloc[i]['month']
        day = rating_df.iloc[i]['day']
        time = Time(year, month, day)
        star = rating_df.iloc[i]['star_avg']
        if asin not in asin_dict:
            asin_dict[asin] = {}
        asin_dict[asin][time] = (star, None, None)
    
    for i in range(len(rank_df)):
        asin = rank_df.iloc[i]['asin']
        year = rank_df.iloc[i]['year']
        month = rank_df.iloc[i]['month']
        day = rank_df.iloc[i]['day']
        time = Time(year, month, day)
        rank = rank_df.iloc[i]['rank']
        if asin not in asin_dict:
            asin_dict[asin] = {}
        if time in asin_dict[asin]:
            asin_dict[asin][time] = (asin_dict[asin][time][0], rank, None)
        else:
            asin_dict[asin][time] = (None, rank, None)
            
    # for each item at each time, there migh`be multiple features
    # we need to store them in a list
    for i in range(len(feature_df)):
        asin = feature_df.iloc[i]['asin']
        year = feature_df.iloc[i]['year']
        month = feature_df.iloc[i]['month']
        day = feature_df.iloc[i]['day']
        time = Time(year, month, day)
        feature = feature_df.iloc[i]['feature']
        star = feature_df.iloc[i]['star']
        if asin not in asin_dict:
            asin_dict[asin] = {}
        if time in asin_dict[asin]:
            if asin_dict[asin][time][2] is None:
                asin_dict[asin][time] = (asin_dict[asin][time][0], asin_dict[asin][time][1], [(feature, star)])
            else:
                asin_dict[asin][time][2].append((feature, star))
        else:
            asin_dict[asin][time] = (None, None, [(feature, star)])
            
    # we need to sort the dict by time
    for asin in asin_dict:
        asin_dict[asin] = dict(sorted(asin_dict[asin].items()))
    
    # 对于rank 和 star， 如果在某个时间的rank和star是缺失的，我们需要用前一个时间的值填充
    for asin in asin_dict:
        last_star, last_rank = 0, 0
        for time in asin_dict[asin]:
            star, rank, features = asin_dict[asin][time]
            if star is None:
                asin_dict[asin][time] = (last_star, rank, features)
            else:
                last_star = star
            if rank is None:
                asin_dict[asin][time] = (star, last_rank, features)
            else:
                last_rank = rank

    # selected_asin_dict = {}
    # for asin in asin_dict:
    #     star_list = [asin_dict[asin][time][0] for time in asin_dict[asin]]
    #     rank_list = [asin_dict[asin][time][1] for time in asin_dict[asin]]
    #     feature_list = [asin_dict[asin][time][2] for time in asin_dict[asin]]
    #     if None not in star_list and None not in rank_list and None not in feature_list:
    #         if sum(star_list) != 0 and sum(rank_list) != 0:
    #             selected_asin_dict[asin] = asin_dict[asin]
    
    # print(f"Before we have {len(asin_dict)} products, after filtering we have {len(selected_asin_dict)} products.")
    # asin_dict = selected_asin_dict
    
    # calculate the delta on star and rank for each product
    feature_2_delta_star = {} # {feature: {feature_star: [delta_star, delta_star, ...]}
    feature_2_delta_rank = {} # {feature: {feature_star: [delta_rank, delta_rank, ...]}
    last_star, last_rank = 0, 0
    for asin in asin_dict:
        for time in asin_dict[asin]:
            star, rank, features = asin_dict[asin][time]
            if features is not None:
                for feature, feature_star in features:
                    if feature not in feature_2_delta_star:
                        feature_2_delta_star[feature] = {}
                        feature_2_delta_rank[feature] = {}
                    if feature_star not in feature_2_delta_star[feature]:
                        feature_2_delta_star[feature][feature_star] = []
                        feature_2_delta_rank[feature][feature_star] = []
                    try:
                        feature_2_delta_star[feature][feature_star].append(float(star) - float(last_star))
                        feature_2_delta_rank[feature][feature_star].append(int(rank.strip('#')) - int(last_rank.strip('#')))
                    except:
                        print(star, last_star, rank, last_rank)
            last_star, last_rank = star, rank
                    
    feature_2_delta_star_avg = {} # {feature: {feature_star: avg_delta_star}
    feature_2_delta_rank_avg = {} # {feature: {feature_star: avg_delta_rank}
    for feature in feature_2_delta_star:
        feature_2_delta_star_avg[feature] = {}
        feature_2_delta_rank_avg[feature] = {}
        for feature_star in feature_2_delta_star[feature]:
            try:
                feature_2_delta_star_avg[feature][feature_star] = sum(feature_2_delta_star[feature][feature_star]) / len(feature_2_delta_star[feature][feature_star])
            except ZeroDivisionError:
                feature_2_delta_star_avg[feature][feature_star] = 0
            try:
                feature_2_delta_rank_avg[feature][feature_star] = sum(feature_2_delta_rank[feature][feature_star]) / len(feature_2_delta_rank[feature][feature_star])
            except ZeroDivisionError:
                feature_2_delta_rank_avg[feature][feature_star] = 0
            
    # plot the delta_star and delta_rank for each feature
    #(1) x-axis: feature_star, y-axis: avg_delta_star
    # 折线图
    plt.figure(figsize=(12, 6))
    for feature in feature_2_delta_star_avg:
        plt.plot(list(feature_2_delta_star_avg[feature].keys()), list(feature_2_delta_star_avg[feature].values()), label=feature)
    plt.xlabel('Feature Star')
    plt.ylabel('Average Delta Star')
    plt.legend()
    plt.show()
    
    
'''
item_list.csv analysis
'''
import matplotlib.pyplot as plt
import seaborn as sns

def plot_ratings_relationship(df):
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='ratings_num', y='rating_5')
    plt.title('Relationship between Total Ratings and Rating 5')
    plt.xlabel('Total Ratings')
    plt.ylabel('Rating 5')
    plt.show()

def plot_page_order_ratings(df):
    plt.figure(figsize=(12, 8))
    sns.scatterplot(data=df, x='page', y='order_in_page', size='ratings_num', legend=False, sizes=(20, 200))
    plt.title('Page and Order in Page vs. Ratings Number')
    plt.xlabel('Page')
    plt.ylabel('Order in Page')
    plt.show()

def plot_description_length_ratings(df):
    # Calculate the length of the description
    df['description_length'] = df['title'].apply(len)

    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='description_length', y='ratings_num')
    plt.title('Relationship between Description Length and Ratings Number')
    plt.xlabel('Description Length')
    plt.ylabel('Total Ratings')
    plt.show()

def plot_price_ratings(df):
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='price_min', y='ratings_num')
    plt.title('Relationship between Minimum Price and Ratings Number')
    plt.xlabel('Minimum Price')
    plt.ylabel('Total Ratings')
    plt.show()


def plot_time_ratings(df):
    # Convert time to datetime if not already
    df['time'] = pd.to_datetime(df['time'])

    plt.figure(figsize=(14, 8))
    sns.lineplot(data=df, x='time', y='ratings_num')
    plt.title('Ratings Number Over Time')
    plt.xlabel('Time')
    plt.ylabel('Total Ratings')
    plt.show()


def analyze_price_fluctuation(df):
    # Calculate price fluctuation
    print(df['price_max'])
    # convert the df series to float
    # if convert fails, we subsitute it with 0
    df['price_max'] = pd.to_numeric(df['price_max'], errors='coerce')
    df['price_min'] = pd.to_numeric(df['price_min'], errors='coerce')
    
    
    df['price_fluctuation'] = abs((df['price_max'] - df['price_min'] ) / df['price_min'])
    # Plot price fluctuation vs rating 5
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='price_fluctuation', y='rating_5')
    plt.title('Relationship between Price Fluctuation and Rating 5')
    plt.xlabel('Price Fluctuation')
    plt.ylabel('Rating 5')
    plt.show()
    
    # Plot price fluctuation vs total ratings
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='price_fluctuation', y='ratings_num')
    plt.title('Relationship between Price Fluctuation and Ratings Number')
    plt.xlabel('Prqice Fluctuation')
    plt.ylabel('Total Ratings')
    plt.show()



def analysis_product_persoanlity():
    from preprocess import get_manager
    from utils import calculate_evenness, calculate_variance
    manager = get_manager()
    # 画一张scatter plot    
    # 用红色表示amazon prime用户，用蓝色表示非amazon prime用户
    # 纵坐标为item_rating_5
    # 横坐标为eveness of star rating
    eveness_list, item_rating_5_list, amazon_prime_list, amazon_choice_list, keyword_num_list = [], [], [], [], []
    item_page_list, item_order_list = [], []
    stock_num_list, stock_mark_list = [], []
    for asin, merchandise in manager.merchandises.items():
        # print out all related information except for the Review-related   
        # print out all keys
        # print(merchandise.info.keys())
        # dict_keys(['ITEM_KIND', 'ITEM_PAGE', 'ITEM_ORDER', 'ITEM_RATINGS_NUM', 'AMAZON_CHOICE', 
        # 'AMAZON_PRIME', 'SPONSORED', 'ITEM_RATING_5', 'PRICE_MIN', 'PRICE_MAX', 'PRICE_UNIT', 
        # 'ITEM_TITLE', 'FULLURL', 'STOCK_NUM', 'STOCK_MARK', 'KEY_WORDS', 'STAR_5_NUM', 'STAR_4_NUM', 
        #  'STAR_3_NUM', 'STAR_2_NUM', 'STAR_1_NUM', 'STAR_AVG'])
        try:
            eveness = calculate_evenness([merchandise.get_info("STAR_5_NUM")[0], merchandise.get_info("STAR_4_NUM")[0], merchandise.get_info("STAR_3_NUM")[0], merchandise.get_info("STAR_2_NUM")[0], merchandise.get_info("STAR_1_NUM")[0]])
            item_rating_5 = (merchandise.get_info("ITEM_RATING_5")[0])
            amazon_prime = (merchandise.get_info('AMAZON_PRIME')[0])
            amazon_choice = (merchandise.get_info('AMAZON_CHOICE')[0])
            keyword_num = len(merchandise.get_info('KEY_WORDS')[0])
        except:
            continue
        try:
            item_page = int(merchandise.get_info('ITEM_PAGE')[0])
            item_order = int(merchandise.get_info('ITEM_ORDER')[0])
        except:
            continue
        try:
            stock_num = merchandise.get_info('STOCK_NUM')[0]
            stock_mark = merchandise.get_info('STOCK_MARK')[0]
        except:
            continue
        eveness_list.append(eveness)
        item_rating_5_list.append(item_rating_5)
        amazon_prime_list.append(amazon_prime)
        amazon_choice_list.append(amazon_choice)
        keyword_num_list.append(keyword_num)
        
        item_page_list.append(item_page)
        item_order_list.append(item_order)
        
        stock_mark_list.append(stock_mark)
        stock_num_list.append(stock_num)

    # # 画图,记得show legend
    # plt.figure(figsize=(10, 6))
    # # 初始化标记是否绘制过图例的布尔变量
    # for i in range(len(eveness_list)):

    #     if amazon_prime_list[i] == 1:
    #         plt.scatter(eveness_list[i], item_rating_5_list[i], color='blue', s=10)
    #     else:
    #         plt.scatter(eveness_list[i], item_rating_5_list[i], color='red', s=10)
    
    # legend_elements = [
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', markersize=10, label='Amazon Prime'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='Non-Amazon Prime')
    # ]
    # plt.legend(handles=legend_elements)

    # plt.xlabel('Eveness of Star Rating')
    # plt.ylabel('Item Rating 5')
    # plt.title('Relationship between Eveness of Star Rating and Item Rating 5')
    # plt.show()
    
    
    # #画一张scatter plot of amazon_choice
    # plt.figure(figsize=(10, 6))
    # for i in range(len(eveness_list)):

    #     if amazon_choice_list[i] == 1:
    #         plt.scatter(eveness_list[i], item_rating_5_list[i], color='blue', s=10)
    #     else:
    #         plt.scatter(eveness_list[i], item_rating_5_list[i], color='red', s=10)
    # legend_elements = [
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', markersize=10, label='Amazon Choice'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='Non-Amazon Choice')
    # ]
    # plt.legend(handles=legend_elements)
    # plt.xlabel('Eveness of Star Rating')
    # plt.ylabel('Item Rating 5')
    # plt.title('Relationship between Eveness of Star Rating and Item Rating 5')
    # plt.show()
    
    # plot a bar plot for average item rating 5 for each keyword number
    keyword_num_2_avg_rating = {}
    for i in range(len(eveness_list)):
        if keyword_num_list[i] not in keyword_num_2_avg_rating:
            keyword_num_2_avg_rating[keyword_num_list[i]] = []
        keyword_num_2_avg_rating[keyword_num_list[i]].append(item_rating_5_list[i])
    for keyword_num in keyword_num_2_avg_rating:
        keyword_num_2_avg_rating[keyword_num] = sum(keyword_num_2_avg_rating[keyword_num]) / len(keyword_num_2_avg_rating[keyword_num])
    plt.figure(figsize=(10, 6))
    plt.ylim(3.5, 5)
    plt.bar(keyword_num_2_avg_rating.keys(), keyword_num_2_avg_rating.values())
    plt.xlabel('Keyword Number')
    plt.ylabel('Average Item Rating 5')
    plt.title('Average Item Rating 5 for Each Keyword Number')
    plt.show()
        
    # # item page and item order scatter plot
    # plt.figure(figsize=(10, 6))
    # plt.scatter(item_page_list, item_order_list, s=10)
    # plt.xlabel('Item Page')
    # plt.ylabel('Item Order')
    # plt.title('Item Page and Item Order Scatter Plot')
    # plt.show()
    
    # # visualize the relationship between fluctuation and stock number in a scatter plot
    # # color the different stock mark with different color
    # plt.figure(figsize=(10, 6))
    # for i in range(len(eveness_list)):
    #     if "real inventory" in stock_mark_list[i].lower():
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='blue', s=10)
    #     elif "limited" in stock_mark_list[i].lower():
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='red', s=10)
    #     elif ">999" in stock_mark_list[i].lower():
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='green', s=10)
    #     elif "-" in stock_mark_list[i].lower():
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='orange', s=10)
    #     elif "/" in stock_mark_list[i].lower():
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='purple', s=10)
    #     else:
    #         plt.scatter(stock_num_list[i], item_rating_5_list[i], color='black', s=10)
    # legend_elements = [
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', markersize=10, label='Real'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='Limited'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='green', markersize=10, label='>999'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='orange', markersize=10, label='-'),
    #     Line2D([0], [0], marker='o', color='w', markerfacecolor='purple', markersize=10, label='/')
    # ]
    # plt.legend(handles=legend_elements)
    # plt.xlabel('Stock Number')
    # plt.ylabel('Item Rating 5')
    # plt.title('Relationship between Stock Number and Item Rating 5')
    # plt.show()
    
    
'''
SENTIMENT ANALYSIS
'''
def analysis_sentiment():
    # bar plot for sentiment score vs rating 5
    scores = [0.952, 0.655, 0.014, -0.164, -0.581]
    xlabels = ["star_5", "star_4", "star_3", "star_2", "star_1"]
    plt.figure(figsize=(10, 6))
    plt.bar(xlabels, scores)
    plt.xlabel('Rating')
    plt.ylabel('Sentiment Score')
    plt.title('Sentiment Score vs. Rating')
    plt.show()
    
    # bar plot for sentiment score vs fluctiation
    fluctuations = [0.4353, 0.215, 0.19268]
    xlabels = ["Positive", "Neutral", "Negative"]
    plt.figure(figsize=(10, 6))
    plt.bar(xlabels, fluctuations)
    plt.xlabel('Sentiment')
    plt.ylabel('Fluctuation')
    plt.title('Sentiment vs. Fluctuation')
    plt.show()
    

def analysis_counterfactual_perspective():
    with open('config.json', 'r') as f:
        config = json.load(f) 
        
    review_content_labels  = config['REVIEW_CONTENT_LABELS']
    review_aspect_labels = config['REVIEW_ASPECT_LABELS']
    
    reduction_on_star_avg_content = [-0.5114, -0.4514, -0.4569,-0.4512, 0.2128,0.1599]
    reduction_on_star_avg_aspect = [-0.5776, -0.1954, -0.2185,-0.2019, 0.0012,0.0947]
    
    reduction_on_star_avg = reduction_on_star_avg_content + reduction_on_star_avg_aspect   
    xlabels = review_content_labels + review_aspect_labels
    # 定义柱子的颜色：正数为绿色，负数为红色
    colors = ['green' if value >= 0 else 'red' for value in reduction_on_star_avg]

    plt.figure(figsize=(10, 6))
    plt.bar(xlabels, reduction_on_star_avg, color=colors)
    plt.xlabel('Aspect')
    plt.xticks(rotation=45)  # 旋转x轴标签45度
    plt.ylabel('Reduction on Star Avg')
    plt.title('Reduction on Star Avg vs. Aspect')
    plt.show()
    
    reduction_on_rank_content = [-25.41, -15.45, -12.28, -13.41, 4.15,3.24]
    reduction_on_rank_aspect = [-13.51, -3.19, -4.25,-0.2019, 1.56, 1.22]
    
    reduction_on_rank = reduction_on_rank_content + reduction_on_rank_aspect
    xlabels = review_content_labels + review_aspect_labels
    # 定义柱子的颜色：正数为绿色，负数为红色
    colors = ['green' if value >= 0 else 'red' for value in reduction_on_rank]
    plt.figure(figsize=(10, 6))
    plt.bar(xlabels, reduction_on_rank, color=colors)
    plt.xlabel('Aspect')
    plt.xticks(rotation=45)  # 旋转x轴标签45度
    plt.ylabel('Reduction on Rank')
    plt.title('Reduction on Rank vs. Aspect')
    plt.show()
    
    
def review_num_2_fluctuation():
    ''' 
    1. Load the data from the file
    2. Calculate the fluctuation for each product
    3. Plot the relationship between the number of reviews and fluctuation in scatter plot
    '''
    from items import Time
    from preprocess import get_manager
    manager = get_manager()
    # we need to store the fluctuation for each product
    asin_2_fluctuation = {}
    for asin, merchandise in manager.merchandises.items():
        try:
            # we need to get the time and star_avg for each product
            time_list = merchandise.get_info('TIME')
            star_avg_list = merchandise.get_info('STAR_AVG')
        except:
            continue
        # we need to sort the time_list
        time_list = sorted(time_list, key = lambda x: Time(x))
        # calculate the fluctuation for each product
        fluctuation = 0
        for i in range(1, len(star_avg_list)):
            fluctuation += abs(star_avg_list[i] - star_avg_list[i - 1])
        asin_2_fluctuation[asin] = fluctuation
    # plot the relationship between the number of reviews and fluctuation
    review_num_2_fluctuation = {}
    for asin in asin_2_fluctuation:
        review_num = len(manager.merchandises[asin].get_info('STAR_AVG'))
        review_num_2_fluctuation[review_num] = asin_2_fluctuation[asin]
    plt.figure(figsize=(10, 6))
    plt.scatter(review_num_2_fluctuation.keys(), review_num_2_fluctuation.values())
    plt.xlabel('Number of Reviews')
    plt.ylabel('Fluctuation')
    plt.title('Relationship between Number of Reviews and Fluctuation')
    plt.show()
    
    
        
if __name__ == "__main__":
    # Load data
    # file_path = 'processed_data/classified_review.csv'  # Replace with your file path
    # df, categories = load_data(file_path)
    # plot_category_correlations(df, categories=categories)
    # plot_category_distribution(df, categories=categories)
    # plot_avg_rating_per_product(df, categories)
    # plot_review_count_per_product(df)
    # plot_rating_distributions(df, categories)
    # plot_correlation_heatmap(df, categories)
    # plot_top_n_products_by_avg_rating(df, categories, n=10)
    # plot_ratings_over_time_all_products(df, categories)
    
    # visualize_star_rank_change_with_time('data/rating_distribution.csv', 'data/rank_list.csv', 'data/by_feature.csv')
    # file_path = 'data/item_list.csv'
    # df = pd.read_csv(file_path)
    # plot_ratings_relationship(df)
    # plot_page_order_ratings(df)
    # plot_description_length_ratings(df)
    # plot_price_ratings(df)
    # plot_time_ratings(df)
    # analyze_price_fluctuation(df)   
    # analysis_product_persoanlity()
    # analysis_sentiment()
    # analysis_counterfactual_perspective()
    
    review_num_2_fluctuation()