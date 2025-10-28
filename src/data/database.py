"""
Database Setup and Management Module
Creates and manages the plants_data table
"""

import logging
from typing import Optional, List, Dict, Any
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

Base = declarative_base()


class PlantData(Base):
    """
    SQLAlchemy model for plants_data table
    """
    __tablename__ = 'plants_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    url_source = Column(String(500), nullable=False, unique=True)
    url_s3 = Column(String(500), nullable=True)
    label = Column(String(50), nullable=False)
    local_path = Column(String(500), nullable=True)
    processed_path = Column(String(500), nullable=True)
    status = Column(String(50), nullable=False, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata = Column(Text, nullable=True)  # JSON string for additional info
    
    def __repr__(self):
        return f"<PlantData(id={self.id}, label={self.label}, status={self.status})>"


class DatabaseManager:
    """
    Database manager for plant classification project
    """
    
    def __init__(self, connection_string: str):
        """
        Initialize database manager
        
        Args:
            connection_string: SQLAlchemy connection string
        """
        self.engine = create_engine(connection_string, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        logger.info(f"Database connection established")
    
    def create_tables(self):
        """Create all tables if they don't exist"""
        Base.metadata.create_all(self.engine)
        logger.info("Database tables created successfully")
    
    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        Base.metadata.drop_all(self.engine)
        logger.warning("All database tables dropped")
    
    def get_session(self) -> Session:
        """Get a new database session"""
        return self.SessionLocal()
    
    def insert_from_dataframe(self, df: pd.DataFrame) -> int:
        """
        Insert records from DataFrame
        
        Args:
            df: DataFrame with plant data
            
        Returns:
            Number of records inserted
        """
        session = self.get_session()
        inserted = 0
        
        try:
            for _, row in df.iterrows():
                # Check if URL already exists
                existing = session.query(PlantData).filter_by(
                    url_source=row['url_source']
                ).first()
                
                if existing:
                    logger.debug(f"Skipping duplicate URL: {row['url_source']}")
                    continue
                
                # Create new record
                plant_data = PlantData(
                    url_source=row['url_source'],
                    url_s3=row.get('url_s3'),
                    label=row['label'],
                    local_path=row.get('local_path'),
                    processed_path=row.get('processed_path'),
                    status=row.get('status', 'pending')
                )
                
                session.add(plant_data)
                inserted += 1
            
            session.commit()
            logger.info(f"Successfully inserted {inserted} records")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error inserting records: {e}")
            raise
        finally:
            session.close()
        
        return inserted
    
    def update_s3_urls(self, url_mapping: Dict[str, str]) -> int:
        """
        Update S3 URLs for existing records
        
        Args:
            url_mapping: Dictionary mapping url_source to url_s3
            
        Returns:
            Number of records updated
        """
        session = self.get_session()
        updated = 0
        
        try:
            for url_source, url_s3 in url_mapping.items():
                record = session.query(PlantData).filter_by(
                    url_source=url_source
                ).first()
                
                if record:
                    record.url_s3 = url_s3
                    record.updated_at = datetime.utcnow()
                    updated += 1
            
            session.commit()
            logger.info(f"Successfully updated {updated} S3 URLs")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating S3 URLs: {e}")
            raise
        finally:
            session.close()
        
        return updated
    
    def get_all_records(self) -> pd.DataFrame:
        """
        Get all records as DataFrame
        
        Returns:
            DataFrame with all plant data
        """
        session = self.get_session()
        
        try:
            records = session.query(PlantData).all()
            
            data = []
            for record in records:
                data.append({
                    'id': record.id,
                    'url_source': record.url_source,
                    'url_s3': record.url_s3,
                    'label': record.label,
                    'local_path': record.local_path,
                    'processed_path': record.processed_path,
                    'status': record.status,
                    'created_at': record.created_at,
                    'updated_at': record.updated_at
                })
            
            return pd.DataFrame(data)
            
        finally:
            session.close()
    
    def get_records_by_label(self, label: str) -> pd.DataFrame:
        """
        Get records filtered by label
        
        Args:
            label: Label to filter by
            
        Returns:
            DataFrame with filtered records
        """
        session = self.get_session()
        
        try:
            records = session.query(PlantData).filter_by(label=label).all()
            
            data = []
            for record in records:
                data.append({
                    'id': record.id,
                    'url_source': record.url_source,
                    'url_s3': record.url_s3,
                    'label': record.label,
                    'status': record.status
                })
            
            return pd.DataFrame(data)
            
        finally:
            session.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get database statistics
        
        Returns:
            Dictionary with statistics
        """
        session = self.get_session()
        
        try:
            total = session.query(PlantData).count()
            
            stats = {
                'total_records': total,
                'by_label': {},
                'by_status': {}
            }
            
            # Count by label
            for label in ['dandelion', 'grass']:
                count = session.query(PlantData).filter_by(label=label).count()
                stats['by_label'][label] = count
            
            # Count by status
            for status in ['pending', 'success', 'failed']:
                count = session.query(PlantData).filter_by(status=status).count()
                stats['by_status'][status] = count
            
            return stats
            
        finally:
            session.close()


def create_connection_string(config: Dict) -> str:
    """
    Create SQLAlchemy connection string from config
    
    Args:
        config: Database configuration dictionary
        
    Returns:
        Connection string
    """
    db_type = config['type']
    user = config['user']
    password = config['password']
    host = config['host']
    port = config['port']
    database = config['name']
    
    return f"{db_type}://{user}:{password}@{host}:{port}/{database}"


def initialize_database(config: Dict, df: Optional[pd.DataFrame] = None):
    """
    Initialize database with schema and optionally load data
    
    Args:
        config: Database configuration
        df: Optional DataFrame to populate database
    """
    logger.info("Initializing database")
    
    # Create connection string
    conn_string = create_connection_string(config)
    
    # Initialize manager
    db_manager = DatabaseManager(conn_string)
    
    # Create tables
    db_manager.create_tables()
    
    # Load data if provided
    if df is not None:
        logger.info("Loading data into database")
        inserted = db_manager.insert_from_dataframe(df)
        logger.info(f"Inserted {inserted} records")
    
    # Print statistics
    stats = db_manager.get_stats()
    logger.info("Database Statistics:")
    logger.info(f"  Total records: {stats['total_records']}")
    logger.info(f"  By label: {stats['by_label']}")
    logger.info(f"  By status: {stats['by_status']}")
    
    return db_manager


if __name__ == "__main__":
    import yaml
    
    # Load config
    with open('configs/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Load processed data
    metadata_csv = f"{config['paths']['raw_data']}/download_metadata.csv"
    
    if os.path.exists(metadata_csv):
        df = pd.read_csv(metadata_csv)
        logger.info(f"Loaded {len(df)} records from {metadata_csv}")
        
        # Initialize database with data
        db_manager = initialize_database(config['database'], df)
        
        logger.info("Database initialization completed")
    else:
        logger.error(f"Metadata file not found: {metadata_csv}")
        logger.info("Creating empty database schema only")
        db_manager = initialize_database(config['database'])
