import matplotlib
import matplotlib.pyplot as plt
import numpy as np


def create_multi_bars(labels, bar_labels,  datas, ylabel, title, tick_step=1, group_gap=0.2, bar_gap=0, rotate_x = False):
    '''
    Create a multi bars plot
    :param labels: x轴刻度标签
    :param bar_labels: 柱子标签
    :param datas: 数据
    :param ylabel: y轴标签
    :param title: 标题
    :param tick_step: x轴刻度间隔
    :param group_gap: 柱子组之间的间隙
    :param bar_gap: 柱子之间的间隙
    :param rotate_x: 是否旋转x轴刻度标签
    '''
    # ticks为x轴刻度
    ticks = np.arange(len(labels)) * tick_step
    # group_num为数据的组数，即每组柱子的柱子个数
    group_num = len(datas)
    # group_width为每组柱子的总宽度，group_gap 为柱子组与组之间的间隙。
    group_width = tick_step - group_gap
    # bar_span为每组柱子之间在x轴上的距离，即柱子宽度和间隙的总和
    bar_span = group_width / group_num
    # bar_width为每个柱子的实际宽度
    bar_width = bar_span - bar_gap
    # baseline_x为每组柱子第一个柱子的基准x轴位置，随后的柱子依次递增bar_span即可
    baseline_x = ticks - (group_width - bar_span) / 2
    for index, y in enumerate(datas):
        plt.bar(baseline_x + index * bar_span, y, bar_width, label = bar_labels[index])
    plt.ylabel(ylabel)
    # rotate xlabel by 90 degree
    if rotate_x:
        plt.xticks(rotation=90)
    plt.title(title)
    plt.legend()
    # x轴刻度标签位置与x轴刻度一致
    plt.xticks(ticks, labels)
    plt.show()
    
REVIEW_CONTENT_LABELS = [
    'performance',
    'durability',
    'ease_of_use',
    'value_for_money',
    'detailed_features',
    'user_scenarios',
]
REVIEW_ASPECT_LABELS = [
    'attitude',
    'satisfaction',
    'detailed',
    'balanced_pros_cons',
    'comparison',
    'photos_exist',
]

review_content_to_sentiment = [[9.87, 9.27, 9.86, 9.68,9.12,9.67], \
    [7.29, 7.68, 5.36, 3.45,8.64,4.24],\
    [3.19,6.99, 1.15,0.41,6.31,2.41]]

review_aspect_to_sentiment = [[9.918, 9.964, 5.64, 4.251,3.563,0.132], \
    [4.192, 3.68, 5.323, 8.63,6.57,0.048],\
    [1.975,2.46, 6.36,9.53,6.24,0.52]]


CHANGE_OF_RANK_DESCRIPTION = [
    [0, -0.2, -0.5, -0.9, -1.4, -2.0, -2.6, -3.3, -4.1, -4.9,\
    -5.8, -6.3, -6.7, -7.1, -7.4, -7.7, -8.0, -8.3, -8.6, -8.9,\
    -9.2, -9.4, -9.46, -9.586, -9.59, -9.9, -9.87, -9.98, -10.178, -10.382,\
    -10.580, -10.783, -10.791, -10.789, -10.82, -10.83, -10.764, -10.956, -11.0, -11.12,\
    -11.14, -11.156, -11.3991, -11.2551, -11.5252, -11.7843, -11.854, -12.04, -12.066, -12.24,\
    -12.221, -12.229, -12.313, -12.3041, -12.547, -12.84, -13.04, -13.21, -13.192, -13.4]
    
]

# create_muli_bars(REVIEW_ASPECT_LABELS, ['Positive', 'Neutral', 'Negative'], \
#     review_aspect_to_sentiment, 'Avg Score', 'Review Aspect on distribution of Sentiment', \
#         tick_step=1, group_gap=0.2, bar_gap=0)

# create_multi_bars(DATE, ["Shorten Description", "Remove Description"], \
#     CHANGE_OF_RANK_DESCRIPTION, 'Avg Score', 'RANK on Change of Description', \
#         tick_step=1, group_gap=0.2, bar_gap=0, rotate_x=True)

'''
Method

Change in LAST_DAY RANK
（网页优先级）
Change in STAR_AVG
Change in ITEM_ORDER
(购买数量）




Only showing the first 10 comments every day
-37.201
-0.6344
-39.195


Only showing the first 20 comments every day
-19.516

-0.41343

-28.1092
Only showing the first 30 comments every day
-5.616
-0.12523
-17.344
Only showing the first 40 comments every day
-2.155
0.0615
-6.385
'''

# create_multi_bars(['Change in LAST_DAY RANK', 'Change in STAR_AVG', 'Change in ITEM_ORDER'],['Only showing the first 10 comments every day', 'Only showing the first 20 comments every day', \
#     'Only showing the first 30 comments every day', 'Only showing the first 40 comments every day'], 
#     [[-37.201, -0.6344, -39.195], [-19.516, -0.41343, -28.1092], [-5.616, -0.12523, -17.344], [-2.155, 0.0615, -6.385]], \
#     'Avg Score', 'RANK on Change of Description', \
#         tick_step=1, group_gap=0.2, bar_gap=0, rotate_x=False)

    # 1 & Game Frustrations and Failures & 7.6\\ 
    # 2 & Game Discoveries and Excitement& 3.5\\
    # 3 & PvP Encounters and Battles &  1.4\\
    # 4 & Exploration and World Interaction&7.6\\
    # 5 & Navigating Game Mechanics& 14.7\\
    # 6 & Streamer-Viewer Interaction & 18.0\\
    # 7 & Game Updates and Patch Notes &6.6 \\
    # 8 & Competitive Strategies and Tactics & 1.9\\
    # 9 & Community Discussions and Events & 10.1\\
    # 10 & Speedruns and Achievements &5.6\\
    # 11 & Game Lore and Story Analysis&2.7\\
    # 12 & Technical Issues and Bug Encounters & 0.5\\
    # 13 & Game Comparisons and Reviews & 0.6\\
    # 14 & Streamer's Personal Stories and Anecdotes &6.9\\
    # 15 & Game-Specific Discussions & 12.3\\
        
        
# import matplotlib.pyplot as plt

# # Data for the pie chart
# labels = ['Game Frustrations and Failures', 'Game Discoveries and Excitement', 'PvP Encounters and Battles', 'Exploration and World Interaction', 'Navigating Game Mechanics', 'Streamer-Viewer Interaction', 'Game Updates and Patch Notes', 'Competitive Strategies and Tactics', 'Community Discussions and Events', 'Speedruns and Achievements', 'Game Lore and Story Analysis', 'Technical Issues and Bug Encounters', 'Game Comparisons and Reviews', 'Streamer\'s Personal Stories and Anecdotes', 'Game-Specific Discussions']
# sizes = [7.6, 3.5, 1.4, 7.6, 14.7, 18.0, 6.6, 1.9, 10.1, 5.6, 2.7, 0.5, 0.6, 6.9, 12.3]
# colors = plt.cm.tab20c.colors  # Use a colormap for better color differentiation

# # Create a pie chart with adjusted size
# fig, ax = plt.subplots(figsize=(8, 6))  # Adjust the figure size as needed
# wedges, texts, autotexts = ax.pie(sizes, colors=colors, autopct='%1.1f%%', startangle=90, pctdistance=0.85)

# # Equal aspect ratio ensures that pie is drawn as a circle
# ax.axis('equal')  

# # add legend with bbox_to_anchor to adjust its position
# # Add legend with adjusted position using bbox_to_anchor
# ax.legend(wedges, labels, title='Chat Topics', loc='center left', bbox_to_anchor=(0.77, 0.5))

# plt.title('Chat Topics Distribution')
# plt.show()

# import matplotlib.pyplot as plt

# # 示例数据
# counts = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
# positive_count = [0.123, 0.339, 0.402, 0.3134, 0.2, 0.18, 0.1794, 0.1786, 0.16901, 0.1701, 0.12, 0.119, 0.061, 0.054, 0.1219, 0.004, 0.041, 0.022, 0.0212, 0.051, 0.001]
# # 创建图表
# plt.figure()

# # 绘制数据
# plt.plot(counts, positive_count, 'r-s', label='Correlation Coefficient')
# # plt.plot(counts, neutral_count, 'g-o', label='neutral count')
# # plt.plot(counts, negative_count, 'b-^', label='negative count')

# # 添加标签和标题
# plt.xlabel('Lag Time(Second)')
# plt.ylabel('Correlation Coefficient')
# plt.title('Correlation Coefficient between Lag Time and Sentiment Count')

# # 添加图例
# plt.legend()

# # 显示图表
# plt.show()
# datas= [[11.23, 12.32, 12.54, 25.61], [4.53, 5.44, 4.61, 24.88], [3.36, 3.45, 3.54, 16.61]]
# datas = list(map(list, zip(*datas)))
# neg_transition_data = [[11.23, 4.53, 3.36], [12.32, 5.44, 3.45], [12.54, 4.61, 3.54], [24.88, 24.88, 16.61 ]]
# neg_transition_data_gift = [[5.44, 1.53, 0.86], [6.32, 1.24, 0.95], [5.44, 1.61, 0.96], [18.92, 18.92, 4.88 ]]
# create_multi_bars(
#     ['Pos 2 Neu', 'Pos 2 Neg',  'Neu 2 Neg',],
#     datas = neg_transition_data,
#     bar_labels = ['RandF', 'DecisionTree', 'Linear', 'Control'],
#     ylabel = 'Chat Message Number(10s, lag = 3s)',
#     title = 'Counterfactual Analysis on Negative Sentiment Transition(Chat Message)',)
# create_multi_bars(
#     ['Pos 2 Neu', 'Pos 2 Neg',  'Neu 2 Neg',],
#     datas = neg_transition_data_gift,
#     bar_labels = ['RandF', 'DecisionTree', 'Linear', 'Control'],
#     ylabel = 'Gift Sum(USD, 10s, lag = 3s)',
#     title = 'Counterfactual Analysis on Negative Sentiment Transition(Gift)',)

# pos_transition_data = [[18.63, 25.14, 25.54], [20.77, 24.94, 24.24], [19.51, 23.55, 23.54], [4.25, 4.25, 16.61 ]]
# pos_transition_data_gift = [[5.12, 19.44, 19.36], [4.28, 18.12, 19.64], [5.12, 19.61, 19.54], [1.65, 1.65, 4.88]] 
# create_multi_bars(
#     ['Neg 2 Neu', 'Neg 2 Pos',  'Neu 2 Pos',],
#     datas = pos_transition_data,
#     bar_labels = ['RandF', 'DecisionTree', 'Linear', 'Control'],
#     ylabel = 'Chat Message Number(10s, lag = 3s)',
#     title = 'Counterfactual Analysis on Positive Sentiment Transition(Chat Message)',)

# create_multi_bars(
#     ['Neg 2 Neu', 'Neg 2 Pos',  'Neu 2 Pos',],
#     datas = pos_transition_data_gift,
#     bar_labels = ['RandF', 'DecisionTree', 'Linear', 'Control'],
#     ylabel = 'Gift Sum(USD, 10s, lag = 3s)',
#     title = 'Counterfactual Analysis on Positive Sentiment Transition(Gift)',)

# cotent_data = [[24.15,29.14,10.25],[24.11,29.55,11.04,],[25.12,29.44,11.06],[15.81,15.81,15.81]]
# create_multi_bars(
#     ['Strategies & Tactics','Speed-run & Achievements', 'Streamer-Viewer Interaction' ],
#     datas = cotent_data,
#     bar_labels = ['RandF', 'DecisionTree', 'Linear', 'Control'],
#     ylabel = 'Chat Message Number(10s, lag = 3s)',
#     title = 'Counterfactual Analysis on Chat Content(Chat Message)',)


def counterfactual_visualization():

    # Data extracted from the table
    methods = [
        "Only showing the first 10 comments every day",
        "Only showing the first 20 comments every day",
        "Only showing the first 30 comments every day",
        "Only showing the first 40 comments every day",
        "Remove pictures",
        "Shorten description to one sentence",
        "Remove description altogether",
        "Comment Sentiment Swap: Positive -> Negative",
        "Comment Sentiment Swap: Neutral -> Negative",
        "Comment Sentiment Swap: Neutral -> Positive",
        "Comment Sentiment Swap: Negative -> Positive"
    ]

    last_day_rank_changes = [-37.201, -19.516, -5.616, -2.155, -36.142, -12.487, -24.728, -56.254, -34.245, 10.227, 16.354]
    star_avg_changes = [-0.6344, -0.41343, -0.12523, 0.0615, -0.5418, -0.0425, -0.156, -0.524, -0.353, 0.118, 0.189]
    item_order_changes = [-39.195, -28.1092, -17.344, -6.385, -16.347, -4.516, -2.145, -31.152, -27.563, 16.417, 28.528]
    # Plotting the first group
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(4)  # the label locations for the first 4 methods
    width = 0.25  # the width of the bars

    rects1 = ax.bar(x - width, last_day_rank_changes[:4], width, label='Change in LAST_DAY RANK')
    rects2 = ax.bar(x, star_avg_changes[:4], width, label='Change in STAR_AVG')
    rects3 = ax.bar(x + width, item_order_changes[:4], width, label='Change in ITEM_ORDER')

    ax.set_xlabel('Method')
    ax.set_ylabel('Change')
    ax.set_title('Changes by Showing Limited Comments')
    ax.set_xticks(x)
    ax.set_xticklabels(methods[:4], rotation=45, ha='right')
    ax.legend()

    fig.tight_layout()
    plt.show()

    # Plotting the second group
    fig, ax = plt.subplots(figsize=(6, 6))
    x = np.arange(1)  # the label location for the Remove pictures method

    rects1 = ax.bar(x - width, last_day_rank_changes[4:5], width, label='Change in LAST_DAY RANK')
    rects2 = ax.bar(x, star_avg_changes[4:5], width, label='Change in STAR_AVG')
    rects3 = ax.bar(x + width, item_order_changes[4:5], width, label='Change in ITEM_ORDER')

    ax.set_xlabel('Method')
    ax.set_ylabel('Change')
    ax.set_title('Changes by Removing Pictures')
    ax.set_xticks(x)
    ax.set_xticklabels([methods[4]], rotation=45, ha='right')
    ax.legend()

    fig.tight_layout()
    plt.show()

    # Plotting the third group
    fig, ax = plt.subplots(figsize=(6, 6))
    x = np.arange(2)  # the label locations for the description methods

    rects1 = ax.bar(x - width, last_day_rank_changes[5:7], width, label='Change in LAST_DAY RANK')
    rects2 = ax.bar(x, star_avg_changes[5:7], width, label='Change in STAR_AVG')
    rects3 = ax.bar(x + width, item_order_changes[5:7], width, label='Change in ITEM_ORDER')

    ax.set_xlabel('Method')
    ax.set_ylabel('Change')
    ax.set_title('Changes by Modifying Descriptions')
    ax.set_xticks(x)
    ax.set_xticklabels(methods[5:7], rotation=45, ha='right')
    ax.legend()

    fig.tight_layout()
    plt.show()

    # Plotting the fourth group
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(4)  # the label locations for the sentiment swap methods

    rects1 = ax.bar(x - width, last_day_rank_changes[7:], width, label='Change in LAST_DAY RANK')
    rects2 = ax.bar(x, star_avg_changes[7:], width, label='Change in STAR_AVG')
    rects3 = ax.bar(x + width, item_order_changes[7:], width, label='Change in ITEM_ORDER')

    ax.set_xlabel('Method')
    ax.set_ylabel('Change')
    ax.set_title('Changes by Swapping Sentiment')
    ax.set_xticks(x)
    ax.set_xticklabels(methods[7:], rotation=45, ha='right')
    ax.legend()

    fig.tight_layout()
    plt.show()

def star_prediction_model_visualization():
    # 数据
    stars = ['Star 1', 'Star 2', 'Star 3', 'Star 4', 'Star 5']
    weights = [0.16289691627025604, 0.20178501307964325, 0.2163553684949875, 0.22319459915161133, 0.2267935872077942]

    # 可视化
    plt.figure(figsize=(10, 6))
    plt.bar(stars, weights, color='skyblue')
    plt.xlabel('Stars')
    plt.ylabel('Delta')
    plt.title('Star Weights Visualization')
    plt.show()
    
star_prediction_model_visualization()
