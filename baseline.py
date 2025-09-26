import pandas as pd
from prophet import Prophet
from preprocess import get_manager
import matplotlib.pyplot as plt
from utils import get_integer, get_float, get_config
config = get_config()
class prophetModel():
    def __init__(self):
        self.model = Prophet()
        self.manager = get_manager(processed_data=False)
        
    def pics(self):
        '''
        use review picture number to predict star rating
        '''
        pic_number_list, review_star_list = [], []
        reviews = self.manager.get_reviews()
        upper_bound = 0
        for review in reviews:
            try:
                pic_number = len(review.get_info('PICS'))
            except:
                pic_number = 0
            if pic_number > upper_bound:
                upper_bound = pic_number
            pic_number_list.append(pic_number)
        # visualize the distribution of picture number
        print("upper bound", upper_bound)
        [plt.hist(pic_number_list, alpha=0.5, label='pic number')]
        plt.xlim(right = upper_bound)
        plt.legend(loc='upper right')
        # Annotate each bar with the counts
        plt.show()
                
            
        
        
    def RANK_ORDER(self):
        '''
        画出rank的平均变化曲线
        从1-27 到 3-27 : 60 days
        '''
        merchandises = self.manager.get_merchandises()
        old_rank_list, new_rank_list = [], []
        for merchandise in merchandises:
            new_rank_order = merchandise.get_info('NEW_RANK_ORDER')
            old_rank_order = merchandise.get_info('OLD_RANK_ORDER')
            if len(new_rank_order) == 60:
                new_rank_list.append(new_rank_order)
            if len(old_rank_order) == 60:
                old_rank_list.append(old_rank_order)
        
            
        # calculate average  for each day
        avg_rank_old = [0] * 60
        avg_rank_new = [0] * 60
        for i in range(60):
            for j in range(len(old_rank_list)):
                avg_rank_old[i] += old_rank_list[j][i]
                avg_rank_new[i] += new_rank_list[j][i]
            avg_rank_old[i] /= len(old_rank_list)
            avg_rank_new[i] /= len(new_rank_list)

        # plot the two lines
        plt.plot(range(1, 61), avg_rank_old, label='old rank')
        plt.plot(range(1, 61), avg_rank_new, label='new rank')
        plt.xlabel('days')
        plt.ylabel('rank')
        plt.title('NEW_RANK(average) & OLD_RANK(average) order change')
        plt.legend()
        plt.show()
        
    def average(self,field_name):
        '''
        画出星级的平均变化曲线
        '''
        merchandises = self.manager.get_merchandises()
        star_list = []
        for merchandise in merchandises:
            star = merchandise.get_info(field_name)
            if len(star) == 60:
                # convert to float using get_float
                star = [get_float(s)[0] for s in star]
                star_list.append(star)
        # calculate average  for each day
        avg_star = [0] * 60
        for i in range(60):
            for j in range(len(star_list)):
                avg_star[i] += star_list[j][i]
            avg_star[i] /= len(star_list)
        # plot the line
        plt.plot(range(1, 61), avg_star, label=field_name)
        plt.xlabel('days')
        plt.xticks(config['DATES'])
        plt.ylabel(field_name)
        plt.title(f'{field_name}(average) order change')
        plt.legend()
        plt.show()
        
      
        
        
            
        
        
        
if __name__ == "__main__": 
    model = prophetModel()
    model.average("STAR_AVG")
