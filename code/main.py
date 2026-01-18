"""
MongoDB CSV Data Importer
Imports all CSV files from the Data folder into MongoDB collections.
Each CSV file becomes a separate collection named after the file.
"""

import os
import pandas as pd
from pymongo import MongoClient
from pathlib import Path
import logging
from typing import Optional
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_mongo_uri() -> str:
    """Read MongoDB URI from text.txt file."""
    # Get the parent directory (where text.txt is located)
    script_dir = Path(__file__).parent.parent
    text_file = script_dir / "text.txt"
    
    if not text_file.exists():
        raise FileNotFoundError(f"text.txt not found at {text_file}")
    
    with open(text_file, 'r') as f:
        for line in f:
            if line.startswith('mongourl'):
                # Extract the URI after the '=' sign
                uri = line.split('=', 1)[1].strip()
                return uri
    
    raise ValueError("MongoDB URI not found in text.txt")


def get_data_folder() -> Path:
    """Get the Data folder path."""
    script_dir = Path(__file__).parent.parent
    data_folder = script_dir / "Data"
    
    if not data_folder.exists():
        raise FileNotFoundError(f"Data folder not found at {data_folder}")
    
    return data_folder


def csv_to_collection_name(csv_filename: str) -> str:
    """Convert CSV filename to MongoDB collection name."""
    # Remove .csv extension and clean up the name
    return csv_filename.replace('.csv', '').replace(' ', '_').lower()


def import_csv_to_mongodb(
    csv_path: Path,
    db,
    collection_name: str,
    batch_size: int = 1000,
    skip_duplicates: bool = True
) -> int:
    """
    Import a CSV file into a MongoDB collection.
    
    Args:
        csv_path: Path to the CSV file
        db: MongoDB database instance
        collection_name: Name of the collection to import into
        batch_size: Number of records to insert at a time
        skip_duplicates: Whether to skip if collection already has data
    
    Returns:
        Number of documents inserted
    """
    logger.info(f"Processing: {csv_path.name}")
    
    collection = db[collection_name]
    
    # Check if collection already has data
    existing_count = collection.count_documents({})
    if existing_count > 0 and skip_duplicates:
        logger.info(f"  Collection '{collection_name}' already has {existing_count} documents. Skipping...")
        return 0
    
    try:
        # Read CSV in chunks to handle large files
        total_inserted = 0
        chunk_number = 0
        
        for chunk in pd.read_csv(csv_path, chunksize=batch_size, on_bad_lines='skip'):
            chunk_number += 1
            
            # Convert DataFrame to list of dictionaries
            # Replace NaN values with None for MongoDB compatibility
            records = chunk.where(pd.notnull(chunk), None).to_dict('records')
            
            if records:
                try:
                    result = collection.insert_many(records, ordered=False)
                    inserted_count = len(result.inserted_ids)
                    total_inserted += inserted_count
                    
                    if chunk_number % 10 == 0:
                        logger.info(f"  Progress: {total_inserted} documents inserted...")
                except Exception as e:
                    logger.warning(f"  Batch insert warning: {e}")
        
        logger.info(f"  Completed: {total_inserted} documents inserted into '{collection_name}'")
        return total_inserted
        
    except Exception as e:
        logger.error(f"  Error processing {csv_path.name}: {e}")
        return 0


def main():
    """Main function to import all CSV files into MongoDB."""
    print("=" * 60)
    print("MongoDB CSV Data Importer")
    print("=" * 60)
    
    # Configuration
    DATABASE_NAME = "amithos_articles"  # Change this if needed
    BATCH_SIZE = 1000
    SKIP_EXISTING = True  # Skip collections that already have data
    
    try:
        # Get MongoDB URI
        mongo_uri = get_mongo_uri()
        logger.info(f"MongoDB URI loaded successfully")
        
        # Get Data folder
        data_folder = get_data_folder()
        logger.info(f"Data folder: {data_folder}")
        
        # Get list of CSV files
        csv_files = list(data_folder.glob("*.csv"))
        logger.info(f"Found {len(csv_files)} CSV files")
        
        if not csv_files:
            logger.warning("No CSV files found in Data folder")
            return
        
        # Print files to be processed
        print("\nCSV files to import:")
        for i, csv_file in enumerate(csv_files, 1):
            size_mb = csv_file.stat().st_size / (1024 * 1024)
            print(f"  {i}. {csv_file.name} ({size_mb:.2f} MB)")
        
        # Ask for confirmation
        print(f"\nDatabase: {DATABASE_NAME}")
        response = input("\nProceed with import? (y/n): ").strip().lower()
        if response != 'y':
            print("Import cancelled.")
            return
        
        # Connect to MongoDB
        logger.info("Connecting to MongoDB...")
        client = MongoClient(mongo_uri)
        
        # Test connection
        client.admin.command('ping')
        logger.info("Successfully connected to MongoDB!")
        
        # Get database
        db = client[DATABASE_NAME]
        
        # Import each CSV file
        print("\n" + "-" * 60)
        total_documents = 0
        successful_imports = 0
        
        for csv_file in csv_files:
            collection_name = csv_to_collection_name(csv_file.name)
            
            try:
                inserted = import_csv_to_mongodb(
                    csv_path=csv_file,
                    db=db,
                    collection_name=collection_name,
                    batch_size=BATCH_SIZE,
                    skip_duplicates=SKIP_EXISTING
                )
                total_documents += inserted
                if inserted > 0:
                    successful_imports += 1
            except Exception as e:
                logger.error(f"Failed to import {csv_file.name}: {e}")
        
        # Summary
        print("\n" + "=" * 60)
        print("Import Summary")
        print("=" * 60)
        print(f"Total CSV files processed: {len(csv_files)}")
        print(f"Successful imports: {successful_imports}")
        print(f"Total documents inserted: {total_documents}")
        print(f"Database: {DATABASE_NAME}")
        
        # List collections
        print("\nCollections in database:")
        for coll_name in db.list_collection_names():
            count = db[coll_name].count_documents({})
            print(f"  - {coll_name}: {count} documents")
        
        # Close connection
        client.close()
        logger.info("MongoDB connection closed")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
