from shopify_scraper import ShopifyScraper
import json

def test_scraper():
    scraper = ShopifyScraper()
    
    test_urls = [
        "memy.co.in",
        "hairoriginals.com"
    ]
    
    for url in test_urls:
        print(f"\nTesting with: {url}")
        print("=" * 50)
        
        try:
            insights = scraper.scrape_store(url)
            
            if insights:
                print(f"Successfully scraped {url}")
                print(f"Products found: {len(insights['product_catalog'])}")
                print(f"Hero products: {len(insights['hero_products'])}")
                print(f"FAQs found: {len(insights['faqs'])}")
                print(f"Social handles: {insights['social_handles']}")
                print(f"Contact details: {insights['contact_details']}")
                
                with open(f"test_results_{url.replace('.', '_')}.json", "w") as f:
                    json.dump(insights, f, indent=2, default=str)
                print(f"Results saved to test_results_{url.replace('.', '_')}.json")
                
            else:
                print(f"Failed to scrape {url}")
                
        except Exception as e:
            print(f"Error testing {url}: {str(e)}")
        
        print("\n" + "=" * 50)

if __name__ == "__main__":
    test_scraper()
