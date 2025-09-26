from items import Manager, Feature
import csv
import logging
from utils import get_integer
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

def get_manager(processed_data = False): 
    manager = Manager()
    
    with open('data/item_list.csv') as file: 
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            asin,year,month,day,kind,\
                page,order_in_page,ratings_num,\
                amazon_choice,amazon_prime,sponsored,\
                rating_5,price_min,price_max,\
                price_unit,title,fullurl,time = row
            if "not" in amazon_choice.lower():
                amazon_choice = 0
            else:
                amazon_choice = 1
            if "not" in amazon_prime.lower():
                amazon_prime = 0
            else:
                amazon_prime = 1
            if "no" in price_min.lower():
                price_min = 0
            if "no" in price_max.lower():
                price_max = 0
                
            manager.add_merchandise(asin)
            manager.add_info(asin,'ITEM_KIND',kind, year, month, day)
            manager.add_info(asin,'ITEM_PAGE',int(page), year, month, day)
            manager.add_info(asin,'ITEM_ORDER',int(order_in_page), year, month, day)
            manager.add_info(asin,'ITEM_RATINGS_NUM',float(ratings_num.strip('#')), year, month, day)
            manager.add_info(asin,'AMAZON_CHOICE',amazon_choice, year, month, day)
            manager.add_info(asin,'AMAZON_PRIME',amazon_prime,  year, month, day)
            manager.add_info(asin,'SPONSORED',sponsored, year, month, day)
            manager.add_info(asin,'ITEM_RATING_5',float(rating_5), year, month, day)
            manager.add_info(asin,'PRICE_MIN',float(price_min), year, month, day)
            manager.add_info(asin,'PRICE_MAX',float(price_max), year, month, day)  
            manager.add_info(asin,'PRICE_UNIT',price_unit,  year, month, day)
            manager.add_info(asin,'ITEM_TITLE',title, year, month, day)
            manager.add_info(asin,'FULLURL',fullurl, year, month, day)
            # manager.add_info(asin,'TIME',time)
    logging.debug(f"[INFO] Finished reading item_list.csv")
    logging.debug(f"[INFO] {len(manager.merchandises)} merchandises in total")
            
    with open('data/rank_list.csv') as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            rank,asin,year,month,day,page_num,\
            order_in_page,time = row
            manager.add_info(asin,'OLD_RANK',rank, year, month, day)
            manager.add_info(asin,'OLD_RANK_PAGE',page_num, year, month, day)
            manager.add_info(asin,'OLD_RANK_ORDER',order_in_page, year, month, day)
            # manager.add_info(asin,'TIME',time)
    logging.debug(f"[INFO] Finished reading rank_list.csv")
    
    with open('data/new_rank_list.csv') as file: #TODO unfinished
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            rank,asin,year,month,day,page,order_in_page,\
            ratings_num,rating_5,price,title,url,time = row
              
            manager.add_info(asin,'NEW_RANK',rank.strip('#'), year, month, day)
            manager.add_info(asin,'NEW_RANK_PAGE',page, year, month, day)
            manager.add_info(asin,'NEW_RANK_ORDER',order_in_page, year, month, day)
            manager.add_info(asin,'RATINGS_NUM',ratings_num, year, month, day)
            manager.add_info(asin,'RATING_5',rating_5, year, month, day)
            manager.add_info(asin,'PRICE',price, year, month, day)
            manager.add_info(asin,'TITLE',title, year, month, day)
    logging.debug(f"[INFO] Finished reading new_rank_list.csv")
    
    with open('data/reviews.csv') as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        last_asin = None
        row_index = 0
        for global_row_index, row in enumerate(csv_reader):
            id_review,asin,year,month,day,reviews_num,title,\
                star,helpful,time_loc,owner,owner_title,\
                verified,vine,component,time = row
            if helpful.strip() == '':
                helpful = '0'
            # replace , with 
            helpful = helpful.replace(',','')
            if star.strip() == '':
                star = '0.0'
            if last_asin != asin:
                row_index = 0
                last_asin = asin
            manager.add_review(asin, id_review) # 不管现在的review有没有，先把review加进去
     
            # 在review（primary key being id_review)存在后，加入一对一对的key-value;
            # every pair of key-value is linked to a time
            # manager.add_review(asin,id_review,'REVIEWS_NUM',reviews_num,year,month,day)
            # manager.add_review(asin,id_review,'TITLE',title,year,month,day)
            # manager.add_review(asin,id_review,'STAR',star,year,month,day)
            # manager.add_review(asin,id_review,'HELPFUL',helpful,year,month,day)
            # manager.add_review(asin,id_review,'TIME_LOC',time_loc,year,month,day)
            # manager.add_review(asin,id_review,'OWNER',owner ,year,month,day)
            # manager.add_review(asin,id_review,'OWNER_TITLE',owner_title,year,month,day)
            # manager.add_review(asin,id_review,'VERIFIED',verified,year,month,day)
            # manager.add_review(asin,id_review,'VINE',vine,year,month,day)
            # manager.add_review(asin,id_reviiew,'COMPONENT',component,year,month,day)

            
            manager.add_review_info(asin,id_review,'REVIEWS_NUM',reviews_num,year,month,day)
            manager.add_review_info(asin,id_review,'TITLE',title)
            manager.add_review_info(asin,id_review,'STAR', float(star)) # for non-time series data, we don't need to store time
            manager.add_review_info(asin,id_review,'HELPFUL',int(helpful))
            manager.add_review_info(asin,id_review,'TIME_LOC',time_loc)
            manager.add_review_info(asin,id_review,'OWNER',owner)
            manager.add_review_info(asin,id_review,'OWNER_TITLE',owner_title)
            manager.add_review_info(asin,id_review,'VERIFIED',verified,year,month,day)
            manager.add_review_info(asin,id_review,'VINE',vine,year,month,day)
            manager.add_review_info(asin,id_review,'COMPONENT',component,year,month,day)
            row_index += 1
    logging.debug(f"[INFO] Finished reading reviews.csv")
            
            
    with open('data/by_feature.csv')as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            asin,year,month,day,feature_num,feature,star,time= row
            feature = Feature(feature_num,feature,star,year,month,day)
            manager.add_feature(asin,feature)
            # manager.add_info(asin,'TIME',time)
    logging.debug(f"[INFO] Finished reading by_feature.csv")
    
    with open('data/inventory.csv') as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            asin,year,month,day,stock_num,stock_mark,time = row
            if stock_num.strip() == '':
                stock_num = 0
            manager.add_info(asin,'STOCK_NUM',int(stock_num),year,month,day)
            manager.add_info(asin,'STOCK_MARK',stock_mark,year,month,day)
            # manager.add_info(asin,'TIME',time)
    logging.debug(f"[INFO] Finished reading inventory.csv")
    
    with open('data/key_words.csv') as file:    
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            # assign the first 7 values, and store rest of the values in a list
            asin,year,month,day,time = row[:5]
            kw_list= row[5:]
            # iterate 2 at a time
            assert (len(kw_list)%2 == 0)
            value_list = []
            for i in range(0,len(kw_list),2):
                key = kw_list[i]
                value = kw_list[i+1]
                value_list.append(value)
            manager.add_info(asin,'KEY_WORDS',value_list,year,month,day)
            # manager.add_info(asin,'TIME',time)
    logging.debug(f"[INFO] Finished reading key_words.csv")
    
    with open('data/picture.csv')as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            id_review,asin,year,month,day,time = row[:6]
            pics = row[6:] 
            # exclude those NONE
            pics = [pic for pic in pics if (pic != 'NONE' and pic != '')]
            manager.add_review_info(asin,id_review,'PICS',pics,year,month,day)
            manager.add_review_info(asin,id_review,'PICS_TIME',time,year,month,day) 

    with open('data/rating_distribution.csv') as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for row in csv_reader:
            asin,year,month,day,star_5,star_4,star_3,star_2,star_1,star_avg,time = row
            manager.add_info(asin,'STAR_5_NUM',int(star_5),year,month,day)
            manager.add_info(asin,'STAR_4_NUM',int(star_4),year,month,day)
            manager.add_info(asin,'STAR_3_NUM',int(star_3),year,month,day)
            manager.add_info(asin,'STAR_2_NUM',int(star_2),year,month,day)
            manager.add_info(asin,'STAR_1_NUM',int(star_1),year,month,day)
            try:
                manager.add_info(asin,'STAR_AVG',float(star_avg),year,month,day)
            except ValueError:
                # 去除末尾的‘星，共'
                star_avg = star_avg[:-3]
                manager.add_info(asin,'STAR_AVG',float(star_avg),year,month,day)
    # add review content classification
    
    # with open("processed_data/classified_review.csv") as file:
    #     csv_reader = csv.reader(file)
    #     next(csv_reader)
    #     for row in csv_reader:
    #         id_review,asin,performance,durability,ease_of_use,value_for_money,detailed_features,user_scenarios = row
    #         manager.add_review_info(asin,id_review,'PERFORMANCE',performance)
    #         manager.add_review_info(asin,id_review,'DURABILITY',durability)
    #         manager.add_review_info(asin,id_review,'EASE_OF_USE',ease_of_use)
    #         manager.add_review_info(asin,id_review,'VALUE_FOR_MONEY',value_for_money)
    #         manager.add_review_info(asin,id_review,'DETAILED_FEATURES',detailed_features)
    #         manager.add_review_info(asin,id_review,'USER_SCENARIOS',user_scenarios)
    # logging.debug(f"[INFO] Finished reading classified_review.csv...")

    
    # with open("processed_data/classified_review_aspect.csv") as file:
    #     csv_reader = csv.reader(file)   
    #     next(csv_reader)
    #     for row in csv_reader:
    #         id_review,asin,attitude,satisfaction,detailed,balanced_pros_cons,comparison,photos_exist = row
    #         photos_exist = 1 if photos_exist != 0 else 0
    #         manager.add_review_info(asin,id_review,'ATTITUDE',attitude)
    #         manager.add_review_info(asin,id_review,'SATISFACTION',satisfaction)
    #         manager.add_review_info(asin,id_review,'DETAILED',detailed)
    #         manager.add_review_info(asin,id_review,'BALANCED_PROS_CONS',balanced_pros_cons)
    #         manager.add_review_info(asin,id_review,'COMPARISON',comparison)
    #         manager.add_review_info(asin,id_review,'PHOTOS_EXIST',photos_exist)
    # logging.debug(f"[INFO] Finished reading classified_review_aspect.csv...")
            

    #####################################
    # review content classification
    if processed_data:
        with open('processed_data/classified_review.csv') as file:
            logging.debug(f"[INFO] Reading processe_data/classified_review.csv...")
            csv_reader = csv.reader(file)
            next(csv_reader)
            for row in csv_reader:
                id_review, asin, performance, durability, ease_of_use, value_for_money, detailed_features, user_scenarios = row
                manager.add_review_info(asin,id_review,'PERFORMANCE',performance)
                manager.add_review_info(asin,id_review,'DURABILITY',durability)
                manager.add_review_info(asin,id_review,'EASE_OF_USE',ease_of_use)
                manager.add_review_info(asin,id_review,'VALUE_FOR_MONEY',value_for_money)
                manager.add_review_info(asin,id_review,'DETAILED_FEATURES',detailed_features)
                manager.add_review_info(asin,id_review,'USER_SCENARIOS',user_scenarios)
                
    return manager

if __name__=="__main__":
    # pass
    manager = get_manager()
    merchandises = manager.get_merchandises()
    for merchandise in merchandises:
        print(merchandise)
        print(merchandise.get_info('STAR_AVG'))
        break
    # review = manager.get_review_by_id(asin,review_id)
    # star= review.get_info('STAR')
    # print(f"Star: {star}")
    # print("pics: ",review.get_info('PICS'))
    # print('pic number",',len(review.get_info('PICS')))