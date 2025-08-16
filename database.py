import pymysql
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()

class StoreData(Base):
    __tablename__ = 'store_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    website_url = Column(String(500), nullable=False)
    product_catalog = Column(JSON)
    hero_products = Column(JSON)
    privacy_policy = Column(Text)
    return_refund_policies = Column(Text)
    faqs = Column(JSON)
    social_handles = Column(JSON)
    contact_details = Column(JSON)
    brand_context = Column(Text)
    important_links = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CompetitorData(Base):
    __tablename__ = 'competitor_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    main_store_id = Column(Integer)
    competitor_url = Column(String(500), nullable=False)
    competitor_name = Column(String(200))
    product_catalog = Column(JSON)
    hero_products = Column(JSON)
    social_handles = Column(JSON)
    contact_details = Column(JSON)
    brand_context = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='', database='shopify_insights'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.engine = None
        self.Session = None
        
    def connect(self):
        try:
            connection_string = f"mysql+pymysql://{self.user}:{self.password}@{self.host}/{self.database}"
            self.engine = create_engine(connection_string)
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            return True
        except Exception as e:
            print(f"Database connection failed: {str(e)}")
            return False
    
    def save_store_data(self, store_data):
        try:
            if not self.Session:
                if not self.connect():
                    return False
            
            session = self.Session()
            
            existing_store = session.query(StoreData).filter_by(website_url=store_data['website_url']).first()
            
            if existing_store:
                existing_store.product_catalog = store_data['product_catalog']
                existing_store.hero_products = store_data['hero_products']
                existing_store.privacy_policy = store_data['privacy_policy']
                existing_store.return_refund_policies = store_data['return_refund_policies']
                existing_store.faqs = store_data['faqs']
                existing_store.social_handles = store_data['social_handles']
                existing_store.contact_details = store_data['contact_details']
                existing_store.brand_context = store_data['brand_context']
                existing_store.important_links = store_data['important_links']
                existing_store.updated_at = datetime.utcnow()
                store_id = existing_store.id
            else:
                new_store = StoreData(
                    website_url=store_data['website_url'],
                    product_catalog=store_data['product_catalog'],
                    hero_products=store_data['hero_products'],
                    privacy_policy=store_data['privacy_policy'],
                    return_refund_policies=store_data['return_refund_policies'],
                    faqs=store_data['faqs'],
                    social_handles=store_data['social_handles'],
                    contact_details=store_data['contact_details'],
                    brand_context=store_data['brand_context'],
                    important_links=store_data['important_links']
                )
                session.add(new_store)
                session.commit()
                store_id = new_store.id
            
            session.commit()
            session.close()
            return store_id
            
        except Exception as e:
            print(f"Error saving store data: {str(e)}")
            if 'session' in locals():
                session.rollback()
                session.close()
            return False
    
    def save_competitor_data(self, main_store_id, competitor_data):
        try:
            if not self.Session:
                if not self.connect():
                    return False
            
            session = self.Session()
            
            new_competitor = CompetitorData(
                main_store_id=main_store_id,
                competitor_url=competitor_data['website_url'],
                competitor_name=competitor_data.get('brand_name', ''),
                product_catalog=competitor_data.get('product_catalog', []),
                hero_products=competitor_data.get('hero_products', []),
                social_handles=competitor_data.get('social_handles', {}),
                contact_details=competitor_data.get('contact_details', {}),
                brand_context=competitor_data.get('brand_context', '')
            )
            
            session.add(new_competitor)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            print(f"Error saving competitor data: {str(e)}")
            if 'session' in locals():
                session.rollback()
                session.close()
            return False
    
    def get_store_data(self, website_url):
        try:
            if not self.Session:
                if not self.connect():
                    return None
            
            session = self.Session()
            store = session.query(StoreData).filter_by(website_url=website_url).first()
            session.close()
            
            if store:
                return {
                    'id': store.id,
                    'website_url': store.website_url,
                    'product_catalog': store.product_catalog,
                    'hero_products': store.hero_products,
                    'privacy_policy': store.privacy_policy,
                    'return_refund_policies': store.return_refund_policies,
                    'faqs': store.faqs,
                    'social_handles': store.social_handles,
                    'contact_details': store.contact_details,
                    'brand_context': store.brand_context,
                    'important_links': store.important_links,
                    'created_at': store.created_at.isoformat() if store.created_at else None,
                    'updated_at': store.updated_at.isoformat() if store.updated_at else None
                }
            
            return None
            
        except Exception as e:
            print(f"Error getting store data: {str(e)}")
            return None
    
    def get_all_stores(self):
        try:
            if not self.Session:
                if not self.connect():
                    return []
            
            session = self.Session()
            stores = session.query(StoreData).all()
            session.close()
            
            return [
                {
                    'id': store.id,
                    'website_url': store.website_url,
                    'created_at': store.created_at.isoformat() if store.created_at else None
                }
                for store in stores
            ]
            
        except Exception as e:
            print(f"Error getting all stores: {str(e)}")
            return []
    
    def get_competitors(self, main_store_id):
        try:
            if not self.Session:
                if not self.connect():
                    return []
            
            session = self.Session()
            competitors = session.query(CompetitorData).filter_by(main_store_id=main_store_id).all()
            session.close()
            
            return [
                {
                    'id': comp.id,
                    'competitor_url': comp.competitor_url,
                    'competitor_name': comp.competitor_name,
                    'created_at': comp.created_at.isoformat() if comp.created_at else None
                }
                for comp in competitors
            ]
            
        except Exception as e:
            print(f"Error getting competitors: {str(e)}")
            return []
