# Shopify Store Insights Fetcher

A Python application that fetches insights from Shopify stores without using the official API.

## Features

- Product Catalog
- Hero Products  
- Privacy Policy
- Return/Refund Policies
- FAQs
- Social Media Handles
- Contact Details
- Brand Context
- Important Links
- Competitor Analysis
- Database Storage

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up MySQL database:
```bash
mysql -u root -p < database_setup.sql
```

## Usage

Run the application:
```bash
python run.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

- `POST /fetch-insights` - Get store insights
- `POST /fetch-insights-with-competitors` - Get insights with competitors
- `GET /store/{url}` - Get stored store data
- `GET /stores` - Get all stores
- `GET /competitors/{id}` - Get competitors
- `GET /health` - Health check

## Testing

Test with sample URLs:
- memy.co.in
- hairoriginals.com

## Database

Uses MySQL to store store data and competitor information.
