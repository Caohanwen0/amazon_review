from chatbot import UnofficialChatBot, ChatBot, ZhipuBot, OpenAIBot
from preprocess import get_manager
from utils import get_integer, get_line_number
import os

#########################################
# PROMPT DEFINITION #
PROMPT_REVIEW_CONTENT = "I am giving you a amazon review. You need to classify it in the following 6 aspects.\
1.The performance(If the product meets the expectation for performance).\
2.How is the durability and Longevity(How long does the product last).\
3.Ease of Use(Whether it is user-friendly).\
4.Value for Money(Check if it is worth the price).\
5.Detailed Features(Reviewers delve into specific features).\
6.User Scenarios(Negative reviews often focus on specific scenarios where the product falls short, providing valuable context).\
For each aspect, You need to answer with a number ranging from 1 to 10. For example, if the review \
expresses a positive opinion on performance, you should answer with a number greater than 5, for example, 7.\
If the review expresses a negative opinion, you should answer with a number less than 5.\
You should answer total 6 numbers, each number should be separated by a comma.\
You don't need to explain your reasoning process or assumptions. If the thing is not mentioned, just give 0. Reply only the numbers.\
For example, a possible reply could be '7,8,9,10,2,1'."


PROMPT_REVIEW_ASPECT = "I am giving you a amazon review. You need to classify it in the following 6 aspects.\
1.Product Appearance(Images capturing the unboxing process provide a detailed look at the product's presentation).\
2.Detail Shots(Close-up photos reveal intricate details, giving a better sense of craftsmanship).\
3.Size and Scale Comparison Objects(Users often include commonobjects in photos for scale, aiding in visualizing the product's size).\
4.Positive Details(Positive reviews are often accompanied by imagesemphasizing specific details).\
5.Negative Details(Negative photos contribute to a holistic understanding of issues mentioned in reviews).\
6.Feature Highlights(Comparison photos often highlight specificfeatures, aiding buyers in distinguishing between similar products).\
For each aspect, You need to answer with a number ranging from 1 to 10. For example, if the review \
expresses a positive opinion on performance, you should answer with a number greater than 5, for example, 7.\
If the review expresses a negative opinion, you should answer with a number less than 5.\
You should answer total 6 numbers, each number should be separated by a comma.\
You don't need to explain your reasoning process or assumptions. If the thing is not mentioned, just give 0. Reply only the numbers.\
For example, a possible reply could be '7,8,9,10,2,1'."
#########################################


def classify_review_content():
    bot = OpenAIBot(initial_prompt=PROMPT_REVIEW_CONTENT, remember_history=False)
    # classify all reviews and store them in csv file
    manager = get_manager()
    reviews = manager.get_reviews()
    os.makedirs('processed_data',exist_ok=True)
    parsed_review_number = get_line_number('processed_data/classified_review.csv') - 1 # minus the header
    with open('processed_data/classified_review.csv','a') as file:
        #file.write('id_review,asin,performance,durability,ease_of_use,value_for_money,detailed_features,user_scenarios\n')
        for review in reviews:
            if parsed_review_number > 0: # skip the parsed reviews
                parsed_review_number -= 1
                continue
            id_review = review.get_id()
            asin = review.get_asin()
            review_content = review.get_content()
            # if is null
            responses = []
            if not review_content or review_content.strip() == "":
                responses = [0,0,0,0,0,0]
            if len(responses) == 0: 
                while True:
                    review_content_prompt = f"Here is my review content: '{review_content}'"
                    responses = bot.get_result(review_content_prompt)
                    responses_integer = get_integer(responses)
                    if len(responses_integer) == 6:
                        print(f"Responses: {responses_integer}")
                        break 
                    else:
                        print(f"Here's my review content: '{review_content}'")
                        print(f"Responses: {responses}")
                        print(f"Responses: {responses_integer}")
                        print("The response is not valid. Try again.")
            file.write(f"{id_review},{asin},{responses_integer[0]},{responses_integer[1]},{responses_integer[2]},{responses_integer[3]},{responses_integer[4]},{responses_integer[5]}\n")

def reclassify_review_content():
    def check_valid_ids(split_line):
        if len(split_line) != 8:
            return False
        for i in range(2, 8):
            if not split_line[i].isdigit():
                return False
        return True
    def is_not_mentioned(item):
        # lowercase
        item = item.lower()
        if 'not mentioned' in item:
            return True
        return False
    # 将已经分类的，但是有问题的review重新分类
    # 发现任何一行的s最后六列不是6个数字的，就重新分类
    bot = OpenAIBot(initial_prompt=PROMPT_REVIEW_CONTENT)
    manager = get_manager(processed_data=False)
    # classify all reviews and store them in csv file
    with open("processed_data/classified_review.csv") as file:
        lines = file.readlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            parts = line.split(',')
            # first we check if the first two column is valid
            if not check_valid_ids(parts):
                # reask the question
                review_id = parts[0]
                asin = parts[1]
                review = manager.get_review_by_id(review_id)
                review_content = review.get_content()
                responses = []
                while True:
                    review_content_prompt = f"Here is my review content: '{review_content}'"
                    responses = bot.get_result(review_content_prompt)
                    responses_integer = get_integer(responses)
                    if len(responses_integer) == 6:
                        print(f"Responses: {responses_integer}")
                        break 
                    else:
                        print(f"Here's my review content: '{review_content}'")
                        print(f"Responses: {responses}")
                        print(f"Responses: {responses_integer}")
                        print("The response is not valid. Try again.")
                with open('processed_data/classified_review_.csv','a') as file:
                    file.write(f"{review_id},{asin},{responses[0]},{responses[1]},{responses[2]},{responses[3]},{responses[4]},{responses[5]}\n")
            else:
                with open('processed_data/classified_review_.csv','a') as file:
                    file.write(f"{line}\n")
                
                
                
            
def classify_review_aspect():
    bot = OpenAIBot(initial_prompt=PROMPT_REVIEW_ASPECT, remember_history=False)
    # classify all reviews and store them in csv file
    manager = get_manager()
    reviews = manager.get_reviews()
    os.makedirs('processed_data',exist_ok=True)
    parsed_review_number = get_line_number('processed_data/classified_review_aspect.csv') - 1 # minus the header
    # if header is not exist, write the header
    if parsed_review_number == -1:
        with open('processed_data/classified_review_aspect.csv','a') as file:
            file.write('id_review,asin,attitude,satisfaction,detailed,balanced_pros_cons,comparison,photos_exist\n')
    with open('processed_data/classified_review_aspect.csv','a') as file:
        #file.write('id_review,asin,performance,durability,ease_of_use,value_for_money,detailed_features,user_scenarios\n')
        for review in reviews:
            if parsed_review_number > 0: # skip the parsed reviews
                parsed_review_number -= 1
                continue
            id_review = review.get_id()
            asin = review.get_asin()
            review_content = review.get_content()
            # if is null
            responses = []
            if not review_content or review_content.strip() == "":
                responses = [0,0,0,0,0,0]
            if len(responses) == 0: 
                while True:
                    review_content_prompt = f"Here is my review content: '{review_content}'"
                    responses = bot.get_result(review_content_prompt)
                    responses_integer = get_integer(responses)
                    if len(responses_integer) == 6:
                        print(f"Responses: {responses_integer}")
                        break 
                    else:
                        print(f"Here's my review content: '{review_content}'")
                        print(f"Responses: {responses}")
                        print(f"Responses: {responses_integer}")
                        print("The response is not valid. Try again.")
            file.write(f"{id_review},{asin},{responses_integer[0]},{responses_integer[1]},{responses_integer[2]},{responses_integer[3]},{responses_integer[4]},{responses_integer[5]}\n")

    
          
def classify_feature():
    bot =  OpenAIBot("[user]I will give you a list of product.Some of them are in chinese but have similar meaning to the english ones.\
You should translate the chinese terms to english.\
Then you should compare them to english ones and discard those that has a equivalent english term.\
Return all the Chinese term that has a similar English equivalence.")
    manager = get_manager()
    features = manager.feature_set
    features_str = ",".join(features)
    print(features_str)
    feature_st = bytes(features_str, 'utf-8').decode('unicode_escape')
    res = bot.get_result(features_str)
    res = res.split(',')
    print(f"Get rid of Chinese features: {len(res)}")
    print(res)
    


 
if __name__=="__main__":
    # classify_review_content()
    classify_review_aspect()