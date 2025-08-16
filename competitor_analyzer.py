import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import time

class CompetitorAnalyzer:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def find_competitors(self, brand_name, website_url):
        try:
            competitors = []
            
            search_queries = [
                f"{brand_name} competitors",
                f"similar brands to {brand_name}",
                f"alternative to {brand_name}",
                f"{brand_name} vs competitors"
            ]
            
            for query in search_queries:
                try:
                    search_results = self.search_web(query)
                    if search_results:
                        competitors.extend(search_results)
                except:
                    continue
            
            unique_competitors = self.remove_duplicates(competitors)
            return unique_competitors[:5]
            
        except Exception as e:
            print(f"Error finding competitors: {str(e)}")
            return []
    
    def search_web(self, query):
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                links = soup.find_all('a', href=True)
                
                results = []
                for link in links:
                    href = link['href']
                    if href.startswith('/url?q='):
                        url = href.split('/url?q=')[1].split('&')[0]
                        if self.is_valid_competitor_url(url):
                            results.append(url)
                
                return results
            
            return []
            
        except Exception as e:
            print(f"Error searching web: {str(e)}")
            return []
    
    def is_valid_competitor_url(self, url):
        try:
            if not url.startswith(('http://', 'https://')):
                return False
            
            domain = urlparse(url).netloc.lower()
            
            excluded_domains = [
                'google.com', 'facebook.com', 'instagram.com', 'twitter.com',
                'youtube.com', 'linkedin.com', 'wikipedia.org', 'amazon.com',
                'flipkart.com', 'myntra.com', 'nykaa.com'
            ]
            
            for excluded in excluded_domains:
                if excluded in domain:
                    return False
            
            return True
            
        except Exception:
            return False
    
    def remove_duplicates(self, competitors):
        seen = set()
        unique = []
        
        for competitor in competitors:
            domain = urlparse(competitor).netloc
            if domain not in seen:
                seen.add(domain)
                unique.append(competitor)
        
        return unique
    
    def analyze_competitor(self, competitor_url):
        try:
            from shopify_scraper import ShopifyScraper
            
            scraper = ShopifyScraper()
            competitor_data = scraper.scrape_store(competitor_url)
            
            if competitor_data:
                competitor_data['brand_name'] = self.extract_brand_name(competitor_url, competitor_data)
            
            return competitor_data
            
        except Exception as e:
            print(f"Error analyzing competitor: {str(e)}")
            return None
    
    def extract_brand_name(self, url, competitor_data):
        try:
            domain = urlparse(url).netloc
            brand_name = domain.split('.')[0]
            
            if competitor_data and competitor_data.get('brand_context'):
                context = competitor_data['brand_context'].lower()
                if brand_name in context:
                    return brand_name.title()
            
            return brand_name.title()
            
        except Exception:
            return "Unknown Brand"
    
    def get_competitor_insights(self, main_brand_url, brand_name):
        try:
            competitors = self.find_competitors(brand_name, main_brand_url)
            
            competitor_insights = []
            
            for competitor_url in competitors:
                try:
                    competitor_data = self.analyze_competitor(competitor_url)
                    if competitor_data:
                        competitor_insights.append({
                            'competitor_url': competitor_url,
                            'data': competitor_data
                        })
                    
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"Error analyzing competitor {competitor_url}: {str(e)}")
                    continue
            
            return competitor_insights
            
        except Exception as e:
            print(f"Error getting competitor insights: {str(e)}")
            return []
