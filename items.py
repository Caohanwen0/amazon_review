'''get information by merchandise/review'''
import logging 
import time




'''
helper functions
'''


def convert_to_int(s):
    # remove all ","
    s = s.replace(',','')
    if s[-2:] == '.0':
        s = s[:-2]
    if s == '':
        return 0
    return int(s)
    

class Time():
    def __init__(self, year, month, day) -> None:
        self.year = year
        self.month = month
        self.day = day
        
    def get_element(self):
        return self.year, self.month, self.day
    
    def get_year(self):
        return self.year
    
    def get_month(self):
        return self.month
    
    def get_day(self):
        return self.day
    
    def __str__(self) -> str:
        return f"{self.year}-{self.month}-{self.day}"
    
    # override the comparison operator
    def __lt__(self, other):
        if int(self.year) < int(other.year):
            return True
        elif int(self.year) == int(other.year):
            if int(self.month) < int(other.month):
                return True
            elif int(self.month) == int(other.month):
                if int(self.day) < int(other.day):
                    return True 
        return False
    
    # override minus sign
    def __sub__(self, other):
        # return the difference in days
        # use real time time
        t1 = time.mktime((self.year, self.month, self.day, 0, 0, 0, 0, 0, 0))
        t2 = time.mktime((other.year, other.month, other.day, 0, 0, 0, 0, 0, 0))
        return int((t1-t2)/(24*60*60))
    

class Feature:
    def __init__(self,feature_num,feature,star,year,month,day) -> None:
        self.time = Time(year, month, day)
        self.feature = feature
        # Feature_set.add(feature) 
        self.feature_num = feature_num
        self.star = star

    def __str__(self):
        return f"    [FEATURE]{self.time}:\n        # {self.feature_num}:{self.feature} with star {self.star}/5.0\n    "
    
   
class ReviewInfo:
    def __init__(self, value, year = None, month = None, day = None) -> None:
        self.value = value
        self.timeVariant = False
        if year is not None:
            self.time = Time(year, month, day) 
            self.timeVariant = True
        else:
            self.time = None
            
    def __str__(self):
        if self.timeVariant:
            return f"{self.time}:{self.value}"
        else:
            return f"{self.value}"
        
    def is_time_variant(self):
        return self.timeVariant
    
    def get_value(self):
        return self.value

class Review:
    # it stores a dist of key: values
    # each values is a list of time: value
    def __init__(self, id_review, asin):
        self.info = {}
        self.info['ID'] = id_review
        self.info['ASIN'] = asin
         
    def __str__(self) -> str:
        s = f"    [REVIEW]\n"
        for key, values in self.info.items():
            s += f"        #{key}:\n"
            for value in values:
                s += f"            {value}\n"  # Iterating over ReviewInfo objects and adding their string representations
        return s
    
    def get_content(self):
        return self.info['COMPONENT'][0].value.strip() 
    
    def get_id(self):
        return self.info['ID']

    def get_asin(self):
        return self.info['ASIN']
     
    def add_info(self, key, value, year, month, day):
        if year not in [None, '']:
            info = ReviewInfo(value, year, month, day)
            if key in self.info:
                self.info[key].append(info)
            else:
                self.info[key] = [info,]
        else:
            self.info[key] = [ReviewInfo(value),]

    def get_publish_time(self):
        return self.info['TIME'][0].time
    
    def has_picture(self):
        if len(self.info['PICS'][0].value) > 0:
            return True 
        return False
    def get_info(self, key):
        return self.info[key][0].get_value()
    
    def get_info_list(self, key):
        '''
        return the list of values of the key in time order
        if it's a time variant, return a list of values
        if not, return a list with ONLY one value
        '''
        if key not in self.info:
            return []
        values = []
        for info in self.info[key]:
            if info.is_time_variant():
                values.append(info.get_value())
            else: # return first value
                return [info.get_value()]
            
        return values
     
class Merchandise:
    def __init__(self, asin):
        self.asin = asin
        self.info = {} # a dict of time: value
        self.reviews = {} # a dict of id_review: Review
        self.features = []
    
    def __str__(self) -> str:
        s = f"[MERCHANDISE] ASIN:{self.asin}\n"
        # sorted by time to print the info
        for key_, item_ in sorted(self.info.items()):
            s += f"    [INFO]{key_}:\n"
            for time_, value_ in sorted(item_.items()):
                s += f"    {time_}:{value_}\n"
        for id_review,review in self.reviews.items():
            s += f"{review}"
        for feature in self.features:
            s += f"{feature}"
        return s
        # for key,value in self.info.items():
        #     s += f"    #{key}:{value}\n"
        # for id_review,review in self.reviews.items():
        #     s += f"{review}"
        # for feature in self.features:
        #     s += f"{feature}"
         
    def add_info(self, key, value, year = None, month = None, day = None):
        time = Time(year, month, day)
        try:
            self.info[key][time] = value
        except KeyError:
            self.info[key] = {}
            self.info[key][time] = value
        
    def add_review(self,id_review):
        #time = Time(year, month, day)
        if id_review in self.reviews:
            pass
        else:
            self.reviews[id_review] = Review(id_review, self.asin)
    
    def add_review_info(self, id_review, key, value, year = None, month = None, day = None):
        try:
            # if the key already exists, update the value
            self.reviews[id_review].add_info(key, value, year, month, day)
        except KeyError:
            # logging.debug('Adding new review first...')
            self.add_review(id_review)
            self.reviews[id_review].add_info(key, value, year, month, day)
    
    def get_review_num(self):
        return len(self.reviews)
    
    def get_review_by_id(self, review_id):
        print(self.reviews[review_id])
        return self.reviews[review_id]
    
    def get_latest_review_info(self, id_review, key):
        # just return the latest one
        time = Time(0,0,0)
        for t in self.reviews[id_review].info.keys():
            if t > time:
                time = t
        return self.reviews[id_review].info[time][key]
           
    def get_review_info(self, id_review, key, year, month, day):
        time = Time(year, month, day)
        try:
            return self.reviews[id_review].info[time][key]
        except KeyError:
            logging.debug(f'No {key} found for review {id_review} at {time}')
            return None
    
    def get_info(self, key, year = None, month = None, day = None):
        if year is not None:
            time = Time(year, month, day)
            try:
                return self.info[key][time]
            except KeyError:
                logging.debug(f'No {key} found at {time}')
                return None
        else:
            # return a list of values in time order
            values = []
            try:
                for time, value in sorted(self.info[key].items()):
                    values.append(value)
                return values
            except:
                return []
    
    def get_helpful_list_by_star(self):
        """Calculate the average helpful of each star rating from 1 to 5

        Args:
            merchandise_id (int): the id of the merchandise

        Returns:
            list: the average helpfulness sorted by star rating
        """
        helpful_list = [[],[],[],[],[]]
        helpful_list_avg = [0,0,0,0,0]
        for id_review,review in self.reviews.items():
            if review.info['STAR'] and review.info['HELPFUL']:
                helpful_list[convert_to_int(review.info['STAR'])-1].append(convert_to_int(review.info['HELPFUL']))
        for i in range(5):
            if len(helpful_list[i]) == 0:
                helpful_list_avg[i] = 0
            else:
                helpful_list_avg[i] = sum(helpful_list[i]) / len(helpful_list[i])
        return helpful_list_avg
    
    def get_average_review_length(self)->float:
        """Calculate the average star rating of a merchandise

        Args:
            merchandise_id (int): the id of the merchandise

        Returns:
            float: the average star rating of the merchandise
        """
        review_lengths = []
        for id_review,review in self.reviews.items():
            review_lengths.append(len(review.info['COMPONENT']))
        if len(review_lengths) == 0:
            return 0.0
        return sum(review_lengths) / len(review_lengths)
     
    def get_average_star_rating(self)->float:
        """Calculate the average star rating of a merchandise

        Args:
            merchandise_id (int): the id of the merchandise

        Returns:
            float: the average star rating of the merchandise
        """
        star_ratings = []
        for id_review,review in self.reviews.items():
            star_ratings.append(float(review.info['STAR']))
        if len(star_ratings) == 0:
            return 0.0
        return sum(star_ratings) / len(star_ratings)
    
    def get_reviews(self):
        # return all review objects (i.e. the values of the reviews dict)
        return self.reviews.values()
    
    def get_asin(self):
        return self.asin
    
    def add_feature(self, feature:Feature):
        self.features.append(feature)
        
class Manager:
    def __init__(self):
        self.merchandises = {}
        self.feature_set = set()
        
    def __str__(self) -> str:
        return f"amazon review"
    
    def add_merchandise(self, asin):
        merchandise = Merchandise(asin)
        self.merchandises[asin] = merchandise
    
    def add_info(self, asin, key, value, year, month, day):
        try:
            self.merchandises[asin].add_info(key, value, year, month, day)
        except KeyError:
            # logging.debug('Adding new merchandise first')
            self.add_merchandise(asin)
            self.add_info(asin, key, value, year, month, day)
    
    def add_review_info(self, asin, id_review, key, value, year = None, month = None, day = None):
        try:
            self.merchandises[asin].add_review_info(id_review, key, value, year, month, day)
        except KeyError:
            # logging.debug('Adding new merchandise first')
            self.add_merchandise(asin)
            self.add_review_info(asin, id_review, key, value, year, month, day)
    
    def get_review_info(self, asin, id_review, key, year = None, month = None, day = None):
        return self.merchandises[asin].get_review_info(id_review, key, year, month, day) 

    def get_helpful_list_by_star(self, asin):
        return self.merchandises[asin].get_helpful_list_by_star()
    
    def get_review_length_list(self, asin):
        review_length_list = []
        for id_review,review in self.merchandises[asin].reviews.items():
            review_length_list.append(len(review.info['COMPONENT']))
        return review_length_list
    
    def get_helpful_list(self, asin):
        helpful_list = []
        for id_review,review in self.merchandises[asin].reviews.items():
            helpful_list.append(convert_to_int(review.info['HELPFUL']))
        return helpful_list
    
    def get_review_num(self, asin):
        return len(self.merchandises[asin].reviews)
    
    def get_review_length(self, asin):
        return self.merchandises[asin].get_average_review_length()
    
    def get_average_star_rating(self, asin)->float:
        """Calculate the average star rating of a merchandise

        Args:
            merchandise_id (int): the id of the merchandise

        Returns:
            float: the average star rating of the merchandise
        """
        return self.merchandises[asin].get_average_star_rating() 
      
    def get_reviews(self):
        # return all reviews
        for merchandise in self.merchandises.values():
            for review in merchandise.get_reviews():
                yield review
    def get_merchandises(self):
        for merchandise in self.merchandises.values():
            yield merchandise
    
    def add_review(self, asin, id_review):
        try:
            self.merchandises[asin].add_review(id_review)
            
        except KeyError:
            # logging.debug('Adding new merchandises first')
            self.add_merchandise(asin)
            self.merchandises[asin].add_review(id_review)

            
    def add_feature(self, asin, feature:Feature):
        self.feature_set.add(feature.feature)   
        try:
            self.merchandises[asin].add_feature(feature)
        except KeyError:
            # logging.debug('Adding new merchandise first')
            self.add_merchandise(asin)
            self.add_feature(asin, feature)
            
    def get_review_by_id(self, asid, review_id):
        return self.merchandises[asid].get_review_by_id(review_id)
    
    def get_merchandise_by_asin(self, asin):
        return self.merchandises[asin]  