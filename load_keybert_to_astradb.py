"""
Script to load existing KeyBERT-enriched data into AstraDB for hybrid querying
"""
import json
import os
from dotenv import load_dotenv
from langchain_astradb import AstraDBVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents.base import Document
from query_hybrid_graph_vector import query_hybrid_graph_vector, interactive_query

# Load environment variables
load_dotenv()


def load_keybert_data_to_astradb(json_file_path):
    """Load KeyBERT-enriched data from JSON file into AstraDB"""
    
    # Read configuration from environment variables
    collection_name = os.getenv("ASTRA_DB_COLLECTION_NAME", "keybert_enhanced")
    embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002") #"text-embedding-3-large")
    
    # Initialize AstraDB
    embedding = OpenAIEmbeddings(model=embedding_model)
    vectorstore = AstraDBVectorStore(
        collection_name=collection_name,
        namespace=os.getenv("ASTRA_DB_KEYSPACE"),
        embedding=embedding,
        token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
        api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
    )
    
    # Load the JSON data
    with open(json_file_path, 'r') as f:
        elements = json.load(f)
    
    print(f"Loaded {len(elements)} elements from {json_file_path}")
    
    # Convert to LangChain Documents
    docs = []
    for element in elements:
        try:
            # Extract data from the element
            element_id = element.get('element_id', element.get('id', None))
            text_content = element.get('text', '') or ''
            metadata = element.get('metadata', {}).copy()
            
            # Add element type if available
            if 'type' in element:
                metadata['element_type'] = element['type']
            
            # Add element ID
            metadata["element_id"] = element_id
            
            # Handle links field
            if "links" in metadata:
                metadata["unstructured_links"] = metadata.pop("links")
            
            doc = Document(
                id=element_id,
                metadata=metadata,
                page_content=text_content,
            )
            docs.append(doc)
            
        except Exception as e:
            print(f"Error processing element: {e}")
            continue
    
    print(f"Converted {len(docs)} elements to LangChain Documents")
    
    # Add documents to AstraDB
    print("Adding documents to AstraDB...")
    vectorstore.add_documents(docs)
    
    print(f"Successfully loaded {len(docs)} documents into AstraDB collection: {collection_name}")
    
    return vectorstore


def demonstrate_hybrid_querying(vectorstore):
    """Demonstrate hybrid querying capabilities"""
    print("\n" + "="*50)
    print("HYBRID QUERYING DEMONSTRATION")
    print("="*50)
    
    # Example queries
    queries = [
        "What are the main topics discussed?",
        "What is the document about?",
        "What are the key concepts?",
        "What technologies are mentioned?",
        "What are the main findings or conclusions?"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. Query: {query}")
        print("-" * 40)
        try:
            answer = query_hybrid_graph_vector(vectorstore, query)
            print(f"Answer: {answer}")
        except Exception as e:
            print(f"Error: {e}")
        print()


def main():
    """Main function to load KeyBERT data and demonstrate querying"""
    
    # Path to your KeyBERT-enriched JSON file
    json_file = "./output/delayed-view-semantics-incremental-data-processing.txt.json"
    
    if not os.path.exists(json_file):
        print(f"JSON file not found: {json_file}")
        print("Please run main_transformers.py first to generate the enriched data")
        return
    
    # Load data into AstraDB
    print("Loading KeyBERT-enriched data into AstraDB...")
    vectorstore = load_keybert_data_to_astradb(json_file)
    
    # Demonstrate hybrid querying
    demonstrate_hybrid_querying(vectorstore)
    
    # Interactive mode
    print("\n" + "="*50)
    print("INTERACTIVE MODE")
    print("="*50)
    print("Starting interactive query session...")
    print("Type 'quit' to exit")
    
    try:
        interactive_query(vectorstore)
    except KeyboardInterrupt:
        print("\nExiting interactive mode...")


if __name__ == "__main__":
    main()
