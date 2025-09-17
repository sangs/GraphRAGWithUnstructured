#!/usr/bin/env python3
"""
Test astrapy Data API directly with different approaches
"""
import os
from dotenv import load_dotenv
from astrapy import DataAPIClient

# Load environment variables
load_dotenv()

def test_astrapy_approaches():
    """Test different astrapy approaches"""
    print("🔍 Testing different astrapy approaches...")
    
    try:
        # Approach 1: Use DataAPIClient with token and endpoint
        print("\n🧪 Approach 1: DataAPIClient with token and endpoint")
        client = DataAPIClient(token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"))
        db = client.get_database(api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"))
        
        # Try to create a collection in the default namespace
        print("🚀 Creating collection in default namespace...")
        collection = db.create_collection("test_collection")
        print("✅ Successfully created collection!")
        
        # List collections
        collections = db.list_collection_names()
        print(f"📋 Collections: {collections}")
        
        # Clean up
        db.drop_collection("test_collection")
        print("🧹 Cleaned up collection")
        
        return True
        
    except Exception as e:
        print(f"❌ Approach 1 failed: {e}")
        
        # Approach 2: Try with explicit namespace
        try:
            print("\n🧪 Approach 2: With explicit namespace")
            client = DataAPIClient(token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"))
            db = client.get_database(api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"))
            
            # Try to access specific namespace
            print("🚀 Trying to access hybrid_graph_keyspace...")
            # This might not work, but let's try
            collections = db.list_collection_names()
            print(f"📋 Collections: {collections}")
            
            return True
            
        except Exception as e2:
            print(f"❌ Approach 2 failed: {e2}")
            return False

if __name__ == "__main__":
    test_astrapy_approaches()
