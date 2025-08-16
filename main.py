from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from shopify_scraper import ShopifyScraper
from database import DatabaseManager
from competitor_analyzer import CompetitorAnalyzer
from urllib.parse import urlparse

app = FastAPI(title="Shopify Store Insights Fetcher", version="1.0.0")

class WebsiteRequest(BaseModel):
    website_url: str

class CompetitorRequest(BaseModel):
    website_url: str
    include_competitors: bool = False

db_manager = DatabaseManager()
competitor_analyzer = CompetitorAnalyzer()

@app.get("/")
def read_root():
    return {"message": "Shopify Store Insights Fetcher API"}

@app.post("/fetch-insights")
async def fetch_store_insights(request: WebsiteRequest):
    try:
        scraper = ShopifyScraper()
        insights = scraper.scrape_store(request.website_url)
        
        if not insights:
            return {"error": "Website not found", "status": 401}
        
        store_id = db_manager.save_store_data(insights)
        insights['store_id'] = store_id
        
        return insights
        
    except Exception as e:
        print(f"Error: {e}")
        return {"error": "Something went wrong", "status": 500}

@app.post("/fetch-insights-with-competitors")
async def fetch_store_insights_with_competitors(request: CompetitorRequest):
    try:
        scraper = ShopifyScraper()
        insights = scraper.scrape_store(request.website_url)
        
        if not insights:
            return {"error": "Website not found", "status": 401}
        
        store_id = db_manager.save_store_data(insights)
        insights['store_id'] = store_id
        
        if request.include_competitors:
            domain = urlparse(request.website_url).netloc
            brand_name = domain.split('.')[0]
            
            competitor_insights = competitor_analyzer.get_competitor_insights(
                request.website_url, brand_name
            )
            
            insights['competitors'] = competitor_insights
            
            for competitor in competitor_insights:
                if competitor['data']:
                    db_manager.save_competitor_data(store_id, competitor['data'])
        
        return insights
        
    except Exception as e:
        print(f"Error: {e}")
        return {"error": "Something went wrong", "status": 500}

@app.get("/store/{website_url:path}")
async def get_store_data(website_url: str):
    try:
        store_data = db_manager.get_store_data(website_url)
        if not store_data:
            return {"error": "Store not found", "status": 404}
        
        return store_data
        
    except Exception as e:
        print(f"Error: {e}")
        return {"error": "Something went wrong", "status": 500}

@app.get("/stores")
async def get_all_stores():
    try:
        stores = db_manager.get_all_stores()
        return {"stores": stores}
        
    except Exception as e:
        print(f"Error: {e}")
        return {"error": "Something went wrong", "status": 500}

@app.get("/competitors/{store_id}")
async def get_competitors(store_id: int):
    try:
        competitors = db_manager.get_competitors(store_id)
        return {"competitors": competitors}
        
    except Exception as e:
        print(f"Error: {e}")
        return {"error": "Something went wrong", "status": 500}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
