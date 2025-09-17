#!/usr/bin/env python3
"""
Test the connect_to_database.py file with specific keyspace
"""
import os
from dotenv import load_dotenv
from astrapy import DataAPIClient

# Load environment variables
load_dotenv()

def test_connection_with_keyspace():
    """Test the database connection with specific keyspace"""
    print("🔍 Testing connection with hybrid_graph_keyspace...")
    
    try:
        # Create client
        client = DataAPIClient()
        
        # Get database with specific keyspace
        database = client.get_database(
            api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
            token=os.getenv("ASTRA_DB_APPLICATION_TOKEN")
        )
        
        # Set the namespace
        database.namespace = "hybrid_graph_keyspace"
        
        print("✅ Successfully connected to database with keyspace!")
        
        # Get database info
        info = database.info()
        print(f"📋 Database info: {info}")
        
        # Try to list collections
        collections = database.list_collection_names()
        print(f"📋 Available collections: {collections}")
        
        # Try to create a test collection
        print("🚀 Creating test collection...")
        test_collection = database.create_collection("test_collection")
        print("✅ Successfully created test collection!")
        
        # Clean up
        database.drop_collection("test_collection")
        print("🧹 Cleaned up test collection")
        
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection_with_keyspace()
