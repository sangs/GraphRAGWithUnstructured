#!/usr/bin/env python3
"""
Test the connect_to_database.py file
"""
import os
from dotenv import load_dotenv
from connect_to_database import connect_to_database

# Load environment variables
load_dotenv()

def test_connection():
    """Test the database connection"""
    print("🔍 Testing connect_to_database.py...")
    
    try:
        # Test the connection
        database = connect_to_database()
        print("✅ Successfully connected to database!")
        
        # Get database info
        info = database.info()
        print(f"📋 Database info: {info}")
        
        # Try to list collections
        collections = database.list_collection_names()
        print(f"📋 Available collections: {collections}")
        
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()
