
import requests
from bs4 import BeautifulSoup
import json
import csv
import time
import random
from urllib.parse import urlencode
import os
from datetime import datetime
import pandas as pd
from tabulate import tabulate

class AmazonScraper:
    def __init__(self):
        # Headers to mimic a real browser
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # List to store scraped products
        self.products = []
    
    def search_products(self, keyword, max_pages=1):
        """
        Search for products on Amazon and scrape basic information
        """
        print(f"Searching for: {keyword}")
        
        for page in range(1, max_pages + 1):
            print(f"Scraping page {page}...")
            
            # Amazon search URL
            search_params = {
                'k': keyword,
                'page': page
            }
            
            search_url = f"https://www.amazon.in/s?{urlencode(search_params)}"
            
            try:
                # Add random delay to avoid being blocked
                time.sleep(random.uniform(1, 3))
                
                response = self.session.get(search_url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find product containers
                products = soup.find_all('div', {'role': 'listitem'})
                # product2 = []
                # for product in products:
                #     product1 = product.select("sg-col-4-of-4 sg-col-20-of-24 s-matching-dir sg-col-16-of-20 sg-col sg-col-12-of-12 sg-col-8-of-8 sg-col-12-of-16")
                #     for prod in product1:
                #         product2.append(prod)


                if not products:
                    print(f"No products found on page {page}")
                    break
                
                # Extract data from each product
                for product in products:
                    product_data = self.extract_product_data(product)
                    if product_data:
                        self.products.append(product_data)
                        print(f"Extracted: {product_data['title']}...")
                
            except requests.RequestException as e:
                print(f"Error fetching page {page}: {e}")
                continue
            except Exception as e:
                print(f"Error parsing page {page}: {e}")
                continue
        return self.products
    def extract_product_data(self, product_element):
        """
        Extract title, image, and description from a product element
        """
        scraped_products = {}
        try:
            # Extract title
            # title_element = product_element.find('h2', class_="a-size-medium a-spacing-none a-color-base a-text-normal")
            
            title_element = product_element.find("div", {"data-cy": "title-recipe"})
            if title_element:
              title_tag = title_element.find("h2")
              if title_tag:
                scraped_products["title"] = title_tag.get_text(strip=True)

    # Extract price
            price_element = product_element.find("div", {"data-cy": "price-recipe"})
            if price_element:
              price_tag = price_element.find('span', class_ = 'a-price-whole')
              scraped_products["price"] = price_tag.get_text(strip=True)

    # Extract reviews
            review_element = product_element.find("div", {"data-cy": "reviews-block"})
            if review_element:
              review_tag =  review_element.find('span', class_= 'a-icon-alt')
              scraped_products["reviews"] = review_tag.get_text(strip=True)

    

            
            
            # title = title_element.get_text(strip=True) if title_element else "No title found"
            
            
            
            
            # Extract product URL for detailed scraping
            
            
            return scraped_products
            # title = list(title.split())
            
           
            
        except Exception as e:
            print(f"Error extracting product data: {e}")
            return None
    
    # def get_detailed_description(self, product_url):
    #     """
    #     Get detailed description from individual product page
    #     """
    #     try:
    #         time.sleep(random.uniform(1, 2))  # Be respectful with requests
            
    #         response = self.session.get(product_url)
    #         response.raise_for_status()
            
    #         soup = BeautifulSoup(response.content, 'html.parser')
            
    #         # Try multiple selectors for product description
    #         description_selectors = [
    #             '#feature-bullets ul',
    #             '#productDescription p',
    #             '#aplus_feature_div',
    #             '.a-unordered-list .a-list-item'
    #         ]
            
    #         for selector in description_selectors:
    #             desc_element = soup.select_one(selector)
    #             if desc_element:
    #                 description = desc_element.get_text(strip=True)
    #                 if len(description) > 50:  # Ensure it's substantial
    #                     return description[:500]  # Limit length
            
    #         return "Detailed description not available"
            
        # except Exception as e:
        #     print(f"Error getting detailed description: {e}")
        #     return "Description unavailable"
    
    def save_to_json(self, filename=None):
        """
        Save scraped products to JSON file
        """
        if not filename:
            filename = f"amazon_products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.products, f, indent=2, ensure_ascii=False)
            
            print(f"Data saved to {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving JSON: {e}")
            return None
    
    # def save_to_csv(self, filename=None):
    #     """
    #     Convert JSON data to CSV format
    #     """
    #     if not self.products:
    #         print("No products to save")
    #         return None
        
    #     if not filename:
    #         filename = f"amazon_products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
    #     try:
    #         fieldnames = ['title', 'image_url', 'description', 'price', 'product_url', 'scraped_at']
            
    #         with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
    #             writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    #             writer.writeheader()
                
    #             for product in self.products:
    #                 writer.writerow(product)
            
    #         print(f"Data saved to CSV: {filename}")
    #         return filename
            
        # except Exception as e:
        #     print(f"Error saving CSV: {e}")
        #     return None
    
    def clear_products(self):
        """
        Clear the products list for a new search
        """
        self.products = []

def main():
    # Example usage
    scraper = AmazonScraper()
    
    # Get search keyword from user
    keyword = input("Enter product keyword to search: ").strip()
    if not keyword:
        keyword = "wireless headphones"  # Default keyword
    
    # Get number of pages
    try:
        max_pages = int(input("Enter number of pages to scrape (default: 1): ") or "1")
    except ValueError:
        max_pages = 1
    
    print(f"\nStarting scrape for '{keyword}' - {max_pages} page(s)")
    print("=" * 50)
    
    # Search and scrape products
    result = scraper.search_products(keyword, max_pages=max_pages)
    
    if result:
         print(f"\nFound {len(result)} products")
        
        # Save to JSON
        #  json_file = results.save_to_json()
        
        # Save to CSV
        # csv_file = scraper.save_to_csv()
        # columns = scraper.products[0].keys()
         df = pd.DataFrame(products for products in result)
         
        # df = pd.DataFrame(scraper.products[0], columns=columns)
        # df = pd.DataFrame()
        # print(scraper.products)
        # print(tabulate(df, headers="keys", tablefmt="grid"))
         
        
        
    
        # csv_file = df.to_csv('amazon_products1.csv', sep= ',', index=False)
        
        # Display first few results
    print("\nFirst 3 products:")
    print("-" * 30)
       
        
        # for i, product in enumerate(scraper.products, 1):
        #     print(f"{i}. Title: {product['title']}")
        #     print(f"   Price: {product['price']}")
        #     print(f"   Description: {product['description'][:100]}...")
        #     print()
    
    # else:
    #  print("No products found. Try a different keyword.")


if __name__ == "__main__":
    main()


