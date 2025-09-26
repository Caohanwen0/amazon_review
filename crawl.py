'''
To crawl the personal information of amazon reviewers
'''
import requests, json, re
from bs4 import BeautifulSoup


def crawl_single_review(id_review):
    url = f"https://www.amazon.com/gp/customer-reviews/{id_review}"
    response = requests.get(url)
    html_content = response.text

    # Print the page content to verify
    print(html_content[:1000])  # Print the first 1000 characters for a quick check

    # Step 3: Parse the Webpage
    soup = BeautifulSoup(html_content, 'html.parser')

    # Step 4: Define the Custom Filter Function
    def profile_link(tag):
        return tag.name == 'a' and tag.has_attr('href') and tag['href'].startswith('/gp/profile/amzn1.account.')

    # Step 5: Find All Matching Links
    profile_links = soup.find_all(profile_link)

    # Step 6: Print the href Attributes
    for link in profile_links:
        print(link['href'])
            
print (crawl_single_review("R2VW51J6FTZZKW"))