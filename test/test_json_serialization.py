#!/usr/bin/env python3
"""
Test JSON serialization fix for Link objects
"""
import json
from langchain_community.graph_vectorstores.links import Link, add_links, get_links
from langchain_core.documents.base import Document

def test_link_serialization():
    """Test that Link objects can be serialized to JSON"""
    print("🔍 Testing Link object JSON serialization...")
    
    # Create a test document
    doc = Document(
        page_content="Test content",
        metadata={"test": "value"}
    )
    
    # Add some links
    add_links(doc, [
        Link.bidir(kind="sections", tag="test_id_1"),
        Link.bidir(kind="sections", tag="test_id_2")
    ])
    
    # Get the links and convert to JSON-serializable format
    links = get_links(doc)
    serializable_links = [
        {
            "kind": link.kind,
            "direction": link.direction,
            "tag": link.tag
        } for link in links
    ]
    
    # Test JSON serialization
    try:
        json_str = json.dumps(serializable_links)
        print("✅ Successfully serialized links to JSON!")
        print(f"📋 Serialized links: {json_str}")
        
        # Test deserialization
        deserialized_links = json.loads(json_str)
        print("✅ Successfully deserialized links from JSON!")
        print(f"📋 Deserialized links: {deserialized_links}")
        
        return True
        
    except Exception as e:
        print(f"❌ JSON serialization failed: {e}")
        return False

if __name__ == "__main__":
    test_link_serialization()
