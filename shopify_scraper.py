import requests
from bs4 import BeautifulSoup
import re
import json
from urllib.parse import urljoin, urlparse
import time

class ShopifyScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def scrape_store(self, website_url):
        try:
            website_url = self.normalize_url(website_url)
            
            store_data = {
                'website_url': website_url,
                'product_catalog': [],
                'hero_products': [],
                'privacy_policy': '',
                'return_refund_policies': '',
                'faqs': [],
                'social_handles': {},
                'contact_details': {},
                'brand_context': '',
                'important_links': {}
            }
            
            store_data['product_catalog'] = self.get_product_catalog(website_url)
            store_data['hero_products'] = self.get_hero_products(website_url)
            store_data['privacy_policy'] = self.get_privacy_policy(website_url)
            store_data['return_refund_policies'] = self.get_return_refund_policies(website_url)
            store_data['faqs'] = self.get_faqs(website_url)
            store_data['social_handles'] = self.get_social_handles(website_url)
            store_data['contact_details'] = self.get_contact_details(website_url)
            store_data['brand_context'] = self.get_brand_context(website_url)
            store_data['important_links'] = self.get_important_links(website_url)
            
            return store_data
            
        except Exception as e:
            print(f"Error scraping store: {str(e)}")
            return None
    
    def normalize_url(self, url):
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url.rstrip('/')
    
    def get_product_catalog(self, website_url):
        try:
            products_url = f"{website_url}/products.json"
            response = self.session.get(products_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for product in data.get('products', []):
                    product_info = {
                        'id': product.get('id'),
                        'title': product.get('title'),
                        'handle': product.get('handle'),
                        'product_type': product.get('product_type'),
                        'vendor': product.get('vendor'),
                        'tags': product.get('tags', []),
                        'price': product.get('variants', [{}])[0].get('price') if product.get('variants') else None,
                        'available': product.get('variants', [{}])[0].get('available') if product.get('variants') else None
                    }
                    products.append(product_info)
                
                return products
            else:
                return self.scrape_products_from_html(website_url)
                
        except Exception as e:
            print(f"Error getting product catalog: {str(e)}")
            return self.scrape_products_from_html(website_url)
    
    def scrape_products_from_html(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            products = []
            product_links = soup.find_all('a', href=re.compile(r'/products/'))
            
            for link in product_links[:20]:
                product_url = urljoin(website_url, link['href'])
                product_info = self.scrape_single_product(product_url)
                if product_info:
                    products.append(product_info)
            
            return products
            
        except Exception as e:
            print(f"Error scraping products from HTML: {str(e)}")
            return []
    
    def scrape_single_product(self, product_url):
        try:
            response = self.session.get(product_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title = soup.find('h1')
            title = title.text.strip() if title else 'Unknown Product'
            
            price = soup.find(class_=re.compile(r'price'))
            price = price.text.strip() if price else 'Price not available'
            
            return {
                'title': title,
                'price': price,
                'url': product_url
            }
            
        except Exception as e:
            print(f"Error scraping single product: {str(e)}")
            return None
    
    def get_hero_products(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            hero_products = []
            
            product_sections = soup.find_all(['div', 'section'], class_=re.compile(r'featured|hero|banner|product'))
            
            for section in product_sections:
                product_links = section.find_all('a', href=re.compile(r'/products/'))
                for link in product_links[:5]:
                    product_info = {
                        'title': link.get('title', ''),
                        'url': urljoin(website_url, link['href'])
                    }
                    hero_products.append(product_info)
            
            return hero_products[:10]
            
        except Exception as e:
            print(f"Error getting hero products: {str(e)}")
            return []
    
    def get_privacy_policy(self, website_url):
        try:
            privacy_urls = [
                f"{website_url}/pages/privacy-policy",
                f"{website_url}/pages/privacy",
                f"{website_url}/privacy-policy",
                f"{website_url}/privacy"
            ]
            
            for url in privacy_urls:
                try:
                    response = self.session.get(url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        content = soup.find(['div', 'main', 'article'])
                        if content:
                            return content.get_text(strip=True)[:1000]
                except:
                    continue
            
            return "Privacy policy not found"
            
        except Exception as e:
            print(f"Error getting privacy policy: {str(e)}")
            return "Privacy policy not found"
    
    def get_return_refund_policies(self, website_url):
        try:
            policy_urls = [
                f"{website_url}/pages/return-policy",
                f"{website_url}/pages/refund-policy",
                f"{website_url}/pages/returns",
                f"{website_url}/return-policy",
                f"{website_url}/refund-policy"
            ]
            
            for url in policy_urls:
                try:
                    response = self.session.get(url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        content = soup.find(['div', 'main', 'article'])
                        if content:
                            return content.get_text(strip=True)[:1000]
                except:
                    continue
            
            return "Return/refund policy not found"
            
        except Exception as e:
            print(f"Error getting return/refund policies: {str(e)}")
            return "Return/refund policy not found"
    
    def get_faqs(self, website_url):
        try:
            faq_urls = [
                f"{website_url}/pages/faq",
                f"{website_url}/pages/faqs",
                f"{website_url}/faq",
                f"{website_url}/faqs"
            ]
            
            faqs = []
            
            for url in faq_urls:
                try:
                    response = self.session.get(url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        faq_items = soup.find_all(['div', 'section'], class_=re.compile(r'faq|question|accordion'))
                        
                        for item in faq_items:
                            question = item.find(['h3', 'h4', 'h5', 'strong'])
                            answer = item.find(['p', 'div'])
                            
                            if question and answer:
                                faqs.append({
                                    'question': question.get_text(strip=True),
                                    'answer': answer.get_text(strip=True)
                                })
                        
                        if faqs:
                            break
                            
                except:
                    continue
            
            return faqs[:10]
            
        except Exception as e:
            print(f"Error getting FAQs: {str(e)}")
            return []
    
    def get_social_handles(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            social_handles = {}
            
            social_patterns = {
                'instagram': r'instagram\.com/([^/\s]+)',
                'facebook': r'facebook\.com/([^/\s]+)',
                'twitter': r'twitter\.com/([^/\s]+)',
                'tiktok': r'tiktok\.com/([^/\s]+)',
                'youtube': r'youtube\.com/([^/\s]+)'
            }
            
            social_links = soup.find_all('a', href=True)
            
            for link in social_links:
                href = link['href']
                for platform, pattern in social_patterns.items():
                    match = re.search(pattern, href)
                    if match and platform not in social_handles:
                        social_handles[platform] = match.group(1)
            
            return social_handles
            
        except Exception as e:
            print(f"Error getting social handles: {str(e)}")
            return {}
    
    def get_contact_details(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            contact_details = {}
            
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            phone_pattern = r'[\+]?[1-9][\d]{0,15}'
            
            page_text = soup.get_text()
            
            emails = re.findall(email_pattern, page_text)
            if emails:
                contact_details['emails'] = list(set(emails[:3]))
            
            phones = re.findall(phone_pattern, page_text)
            if phones:
                contact_details['phones'] = list(set(phones[:3]))
            
            contact_links = soup.find_all('a', href=re.compile(r'mailto:|tel:'))
            for link in contact_links:
                href = link['href']
                if href.startswith('mailto:'):
                    email = href.replace('mailto:', '')
                    if email not in contact_details.get('emails', []):
                        if 'emails' not in contact_details:
                            contact_details['emails'] = []
                        contact_details['emails'].append(email)
                elif href.startswith('tel:'):
                    phone = href.replace('tel:', '')
                    if phone not in contact_details.get('phones', []):
                        if 'phones' not in contact_details:
                            contact_details['phones'] = []
                        contact_details['phones'].append(phone)
            
            return contact_details
            
        except Exception as e:
            print(f"Error getting contact details: {str(e)}")
            return {}
    
    def get_brand_context(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            about_sections = soup.find_all(['div', 'section'], class_=re.compile(r'about|story|mission|vision'))
            
            for section in about_sections:
                text = section.get_text(strip=True)
                if len(text) > 50:
                    return text[:500]
            
            main_content = soup.find(['main', 'div'], class_=re.compile(r'main|content|hero'))
            if main_content:
                return main_content.get_text(strip=True)[:500]
            
            return "Brand context not available"
            
        except Exception as e:
            print(f"Error getting brand context: {str(e)}")
            return "Brand context not available"
    
    def get_important_links(self, website_url):
        try:
            response = self.session.get(website_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            important_links = {}
            
            link_patterns = {
                'order_tracking': r'track|tracking|order.*status',
                'contact_us': r'contact|contact.*us',
                'blogs': r'blog|news|articles',
                'about': r'about|story|mission',
                'shipping': r'shipping|delivery',
                'size_guide': r'size.*guide|sizing'
            }
            
            all_links = soup.find_all('a', href=True)
            
            for link in all_links:
                href = link['href']
                text = link.get_text(strip=True).lower()
                
                for pattern_name, pattern in link_patterns.items():
                    if re.search(pattern, text) or re.search(pattern, href):
                        if pattern_name not in important_links:
                            important_links[pattern_name] = urljoin(website_url, href)
                            break
            
            return important_links
            
        except Exception as e:
            print(f"Error getting important links: {str(e)}")
            return {}
