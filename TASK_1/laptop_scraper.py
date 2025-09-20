import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

class LaptopScraper:
    def __init__(self, base_url="https://www.flipkart.com/search?q=laptop&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off", max_pages=1):
        self.base_url = base_url
        self.max_pages = max_pages
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.data = []

    def get_page_soup(self, url, retries=3):
        for attempt in range(retries):
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                return BeautifulSoup(response.content, 'html.parser')
            except requests.RequestException as e:
                print(f"Error fetching {url} (attempt {attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    return None
        return None

    def extract_laptop_data(self, soup):
        products = soup.find_all("div", class_="_75nlfW")
        print(f"Found {len(products)} products with class '_75nlfW'")
        if products:
            print("Sample product HTML:")
            print(products[0].prettify()[:500])
        for product in products:
            try:
                name_elem = product.find("div", class_="KzDlHZ")
                price_elem = product.find("div", class_="Nx9bqj _4b5DiR")
                rating_elem = product.find("div", class_="XQDdHH")

                name = name_elem.text.strip() if name_elem else "N/A"
                price = price_elem.text.strip() if price_elem else "N/A"
                rating = rating_elem.text.strip() if rating_elem else "N/A"

                print(f"Extracted: Name={name}, Price={price}, Rating={rating}")

                self.data.append({
                    "Name": name,
                    "Price": price,
                    "Rating": rating
                })
            except AttributeError as e:
                print(f"Error extracting data: {e}")
                continue

    def scrape_all_pages(self):
        for page in range(1, self.max_pages + 1):
            if page == 1:
                current_url = self.base_url
            else:
                current_url = self.base_url + f"&page={page}"
            print(f"Scraping page {page}: {current_url}")
            soup = self.get_page_soup(current_url)
            if soup:
                self.extract_laptop_data(soup)
            else:
                print(f"Failed to fetch page {page}")
                break
            # Add delay to be respectful
            time.sleep(random.uniform(1, 3))

    def save_to_csv(self, filename="scraped_laptops.csv"):
        if self.data:
            df = pd.DataFrame(self.data)
            try:
                df.to_csv(filename, index=False, encoding="utf-8-sig")
                print(f"Data saved to {filename}")
                print(df.head())
            except PermissionError:
                backup_filename = "scraped_laptops_backup.csv"
                print(f"Permission denied for {filename}. Trying {backup_filename}...")
                try:
                    df.to_csv(backup_filename, index=False)
                    print(f"Data saved to {backup_filename}")
                    print(df.head())
                except Exception as e:
                    print(f"Failed to save data: {e}")
        else:
            print("No data to save.")

if __name__ == "__main__":
    scraper = LaptopScraper(max_pages=10)  # Scrape first 5 pages
    scraper.scrape_all_pages()
    scraper.save_to_csv()
