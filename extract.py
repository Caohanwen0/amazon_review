from preprocess import get_manager
import logging, csv, tqdm, urllib, os
def downlaod_pics():
    manager = get_manager()
    for asin,merchandise in tqdm.tqdm(manager.merchandises.items()):
        # iterate over all reviews
        for id_review,review in merchandise.reviews.items():
            try:
                pics = review.info['PICS']
                id_review = review.info['ID']
            except:
                continue
        
            failed_pics = []
            for step, pic in enumerate(pics):
                pic = pic.strip()
                if len(pic) > 0:
                    download_path = f"pictures/{asin}_{id_review}_{step}.jpg"
                    save_folder = os.path.dirname(download_path)
                    if not os.path.exists(save_folder):
                        os.makedirs(save_folder)
                    if os.path.exists(download_path):
                        continue
                    try:
                        urllib.request.urlretrieve(pic, download_path)
                    except:
                        logging.debug(f"Failed to download {pic}")
                        exit(0)
                        failed_pics.append((download_path,pic))
            if len(failed_pics) > 0:
                # dump them into a file
                with open('failed_pics.csv','a') as f:
                    csv_writer = csv.writer(f)
                    for download_path,pic in failed_pics:
                        csv_writer.writerow([download_path,pic])
                
    logging.debug(f"Finished downloading pics")         
    
if __name__ == '__main__':
    downlaod_pics()