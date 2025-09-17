#!/usr/bin/env python3
"""
Test script for connect_to_database.py function
This allows debugging the connect_to_database function
"""
import os
from dotenv import load_dotenv
from connect_to_database import connect_via_endpoint_database

# Load environment variables
load_dotenv()

def test_connect_to_database():
    """Test the connect_to_database function"""
    print("🔍 Testing connect_to_database function...")
    
    try:
        # Test the connection
        database = connect_via_endpoint_database()
        print("✅ Successfully connected to database!")
        
        # Get database info
        info = database.info()
        print(f"📋 Database info:")
        print(f"  - ID: {info.id}")
        print(f"  - Name: {info.name}")
        print(f"  - Status: {info.status}")
        print(f"  - Environment: {info.environment}")
        print(f"  - Cloud Provider: {info.cloud_provider}")
        print(f"  - Region: {info.region}")
        print(f"  - Keyspaces: {info.keyspaces}")
        
        # Try to list collections (this might fail due to Data API issues)
        try:
            collections = database.list_collection_names()
            print(f"📋 Available collections: {collections}")
        except Exception as e:
            print(f"⚠️  Could not list collections (Data API issue): {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connect_to_database()
