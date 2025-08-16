import uvicorn
from main import app

if __name__ == "__main__":
    print("Starting Shopify Store Insights Fetcher...")
    print("API will be available at: http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
