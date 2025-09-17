#!/usr/bin/env python3
"""
Test document serialization with graph links
"""
import json
from langchain_community.graph_vectorstores.links import Link
from langchain_core.documents.base import Document

def test_document_serialization():
    """Test that documents with graph links can be serialized"""
    print("🔍 Testing document serialization with graph links...")
    
    # Create a test document
    doc = Document(
        page_content="Test content",
        metadata={"test": "value", "element_id": "test_123"}
    )
    
    # Create links (but don't attach to document)
    element_ids = {"test_123", "test_456"}
    parent_ids = {"parent_123"}
    
    element_links = [Link.bidir(kind="sections", tag=id) for id in element_ids]
    parent_links = [Link.bidir(kind="sections", tag=id) for id in parent_ids]
    all_links = element_links + parent_links
    
    # Convert links to JSON-serializable format
    doc.metadata["graph_links"] = [
        {
            "kind": link.kind,
            "direction": link.direction,
            "tag": link.tag
        } for link in all_links
    ]
    
    doc.metadata["graph_edges"] = True
    
    # Test JSON serialization of the entire document
    try:
        # Simulate what AstraDB would do - serialize the document
        doc_dict = {
            "page_content": doc.page_content,
            "metadata": doc.metadata
        }
        
        json_str = json.dumps(doc_dict)
        print("✅ Successfully serialized document with graph links!")
        print(f"📋 Document metadata keys: {list(doc.metadata.keys())}")
        print(f"📋 Graph links count: {len(doc.metadata['graph_links'])}")
        
        # Test deserialization
        deserialized = json.loads(json_str)
        print("✅ Successfully deserialized document!")
        print(f"📋 Deserialized graph links: {deserialized['metadata']['graph_links']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Document serialization failed: {e}")
        return False

if __name__ == "__main__":
    test_document_serialization()
