import asyncio
import os
import json
import unstructured_client
from unstructured_client.models import shared, errors
from dotenv import load_dotenv

from langchain_astradb import AstraDBVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents.base import Document
from langchain_community.graph_vectorstores.links import Link, add_links, get_links
from langchain_graph_retriever.transformers.keybert import KeyBERTTransformer
from query_hybrid_graph_vector import query_hybrid_graph_vector, interactive_query, demo_query, interactive_vectorquery

# Load environment variables
load_dotenv()


class EnhancedGraphRAG:
    def __init__(self):
        # Read configuration from environment variables
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")
        self.collection_name = os.getenv("ASTRA_DB_COLLECTION_NAME", "enhanced_graphrag")
        self.save_dir = os.getenv("SAVE_DIR", "./output/enhanced_data/")
        
        # Check for required environment variables
        required_vars = {
            "ASTRA_DB_APPLICATION_TOKEN": os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
            "ASTRA_DB_API_ENDPOINT": os.getenv("ASTRA_DB_API_ENDPOINT"),
            "ASTRA_DB_KEYSPACE": os.getenv("ASTRA_DB_KEYSPACE"),
            "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
            "UNSTRUCTURED_API_KEY": os.getenv("UNSTRUCTURED_API_KEY"),
        }
        
        missing_vars = [var for var, value in required_vars.items() if not value]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}. Please check your .env file.")
        
        # Initialize OpenAI embeddings
        self.embedding = OpenAIEmbeddings(model=self.embedding_model)
        
        # Initialize AstraDB with environment variables
        self.vectorstore = AstraDBVectorStore(
            collection_name=self.collection_name,
            namespace=os.getenv("ASTRA_DB_KEYSPACE", "hybrid_graph_keyspace"),
            embedding=self.embedding,
            token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
            api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
        )
        
        # Initialize KeyBERT transformer
        self.keybert_transformer = KeyBERTTransformer()
        
        # List of URLs to download
        #self.urls = ["https://arxiv.org/pdf/2404.16130"]
        
        # Ensure the directory exists
        os.makedirs(self.save_dir, exist_ok=True)

    async def partition_file_via_api(self, filename):
        """Partition file using Unstructured API"""
        api_key = os.getenv("UNSTRUCTURED_API_KEY")
        if not api_key:
            raise ValueError("UNSTRUCTURED_API_KEY environment variable is required")
        
        client = unstructured_client.UnstructuredClient(
            api_key_auth=api_key
        )
        
        req = {
            "partition_parameters": {
                "files": {
                    "content": open(filename, "rb"),
                    "file_name": os.path.basename(filename),
                },
                "strategy": shared.Strategy.AUTO,
                "vlm_model": "gpt-4o",
                "vlm_model_provider": "openai",
                "languages": ['eng'],
                "split_pdf_page": True, 
                "split_pdf_allow_failed": True,
                "split_pdf_concurrency_level": 15
            }
        }

        try:
            res = await client.general.partition_async(request=req)
            return res.elements
        except errors.UnstructuredClientError as e:
            print(f"Error partitioning {filename}: {e.message}")
            return []

    def convert_elements_to_documents(self, elements):
        """Convert Unstructured elements to LangChain Documents"""
        docs = []
        for element in elements:
            try:
                # Handle both dictionary elements and Unstructured element objects
                if isinstance(element, dict):
                    # Element is already a dictionary
                    element_id = element.get('element_id', element.get('id', None))
                    text_content = element.get('text', '') or ''
                    metadata = element.get('metadata', {}).copy() if element.get('metadata') else {}
                    
                    # Add element type if available
                    if 'type' in element:
                        metadata['element_type'] = element['type']
                        
                else:
                    # Element is an Unstructured element object
                    element_id = getattr(element, 'id', None)
                    text_content = getattr(element, 'text', '') or ''
                    
                    # Safely handle metadata conversion
                    if element.metadata is None:
                        metadata = {}
                    elif hasattr(element.metadata, 'to_dict'):
                        metadata = element.metadata.to_dict()
                    elif isinstance(element.metadata, dict):
                        metadata = element.metadata.copy()
                    else:
                        metadata = {}
                
                # Ensure metadata is a dictionary
                if not isinstance(metadata, dict):
                    metadata = {}
                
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
                print(f"Element type: {type(element)}")
                print(f"Element content: {element}")
                continue
        
        return docs

    def enrich_documents_with_keybert(self, docs):
        """Enrich documents with KeyBERT keywords"""
        print("Enriching documents with KeyBERT keywords...")
        try:
            enriched_docs = self.keybert_transformer.transform_documents(docs)
            print(f"Successfully enriched {len(enriched_docs)} documents with keywords")
            return enriched_docs
        except Exception as e:
            print(f"Error in KeyBERT enrichment: {e}")
            return docs  # Return original docs if enrichment fails

    def add_graph_edges(self):
        """Add graph edges to documents"""
        print("Adding graph edges...")
        while True:
            to_extend = self.vectorstore.metadata_search(filter={"graph_edges": {"$exists": False}}, n=1000)
            if len(to_extend) == 0:
                break

            for doc in to_extend:
                element_ids = set()
                parent_ids = set()

                # Incoming edge from the element ID generated by Unstructured
                element_ids.add(doc.metadata["element_id"])

                if "parent_id" in doc.metadata:
                    # Outgoing edge to the parent ID generated by Unstructured
                    parent_ids.add(doc.metadata["parent_id"])

                if "metadata" in doc.metadata and "orig_elements" in doc.metadata["metadata"]:
                    # Extract Unstructured elements nested in composite elements
                    import base64
                    import zlib
                    decoded_b64_bytes = base64.b64decode(doc.metadata["metadata"]["orig_elements"])
                    elements_json_bytes = zlib.decompress(decoded_b64_bytes)
                    elements_json_str = elements_json_bytes.decode("utf-8")
                    element_dicts = json.loads(elements_json_str)

                    for original_element in element_dicts:
                        # Incoming edge from the nested element's ID
                        element_ids.add(original_element["element_id"])

                        if "parent_id" in original_element["metadata"]:
                            # Outgoing edge to the nested element's parent ID
                            parent_ids.add(original_element["metadata"]["parent_id"])

                # Create links for graph structure (but don't attach to document yet)
                element_links = [Link.bidir(kind="sections", tag=id) for id in element_ids]
                parent_links = [Link.bidir(kind="sections", tag=id) for id in parent_ids]
                all_links = element_links + parent_links

                # Convert links to JSON-serializable format for storage
                doc.metadata["graph_links"] = [
                    {
                        "kind": link.kind,
                        "direction": link.direction,
                        "tag": link.tag
                    } for link in all_links
                ]

                doc.metadata.update(graph_edges=True)

            # Update the documents to include graph edges
            self.vectorstore.add_documents(to_extend)

    async def process_file_with_enhancement(self, filename):
        """Process a single file with full enhancement pipeline"""
        print(f"Processing file: {filename}")
        
        # Step 1: Partition with Unstructured
        elements = await self.partition_file_via_api(filename)
        if not elements:
            print(f"No elements found in {filename}")
            return
        
        # Step 2: Convert to LangChain Documents
        docs = self.convert_elements_to_documents(elements)
        print(f"Converted {len(docs)} elements to documents")
        
        # Step 3: Enrich with KeyBERT keywords
        enriched_docs = self.enrich_documents_with_keybert(docs)
        
        # Step 4: Add to vectorstore
        print(f"Adding {len(enriched_docs)} enriched documents to vectorstore...")
        self.vectorstore.add_documents(enriched_docs)
        
        # Step 5: Add graph edges
        self.add_graph_edges()
        
        print(f"Successfully processed {filename}")

    async def process_files(self, input_files=None):
        """Process multiple files with the enhanced pipeline"""
        if input_files is None:
            input_files = ["input/delayed-view-semantics-incremental-data-processing.txt"]
        
        if isinstance(input_files, str):
            input_files = input_files.split(",")
        
        print(f"Processing {len(input_files)} files with enhanced GraphRAG pipeline...")
        
        for filename in input_files:
            filename = filename.strip()
            if os.path.exists(filename):
                await self.process_file_with_enhancement(filename)
            else:
                print(f"File not found: {filename}")

    def query(self, question):
        """Query the enhanced graph vector store"""
        print(f"Querying: {question}")
        answer = query_hybrid_graph_vector(self.vectorstore, question)
        print(f"Answer: {answer}")
        return answer

    def get_vectorstore(self):
        """Get the vectorstore"""
        return self.vectorstore

    def interactive_query(self):
        """Start an interactive query session"""
        interactive_query(self.vectorstore)

    def interactive_vectorquery(self):
        """Start an interactive query session"""
        interactive_vectorquery(self.vectorstore)

    def demo_query(self, question="How does Graph RAG work?"):
        """Run a demo query"""
        return demo_query(self.vectorstore, question)

    def get_document_stats(self):
        """Get statistics about the stored documents"""
        try:
            # Get all documents to analyze
            all_docs = self.vectorstore.metadata_search(filter={}, n=10000)
            
            stats = {
                "total_documents": len(all_docs),
                "documents_with_keywords": 0,
                "documents_with_graph_edges": 0,
                "element_types": {},
                "keyword_examples": []
            }
            
            for doc in all_docs:
                # Check for keywords (KeyBERT enrichment)
                if "keywords" in doc.metadata:
                    stats["documents_with_keywords"] += 1
                    if len(stats["keyword_examples"]) < 5:
                        stats["keyword_examples"].append({
                            "id": doc.id,
                            "keywords": doc.metadata.get("keywords", [])
                        })
                
                # Check for graph edges
                if "graph_edges" in doc.metadata:
                    stats["documents_with_graph_edges"] += 1
                
                # Count element types
                element_type = doc.metadata.get("element_type", "unknown")
                stats["element_types"][element_type] = stats["element_types"].get(element_type, 0) + 1
            
            return stats
        except Exception as e:
            print(f"Error getting document stats: {e}")
            return {}

    
   
    def visualize_hybrid_query(self, question, k=10, depth=6):
        """Query using hybrid graph approach and return both result and documents"""
        from query_hybrid_graph_vector import visualize_hybrid_query
        return visualize_hybrid_query(self.vectorstore, question, k, depth)

    def visualize_vector_query(self, question, k=10):
        """Query using vector search only and return both result and documents"""
        from query_hybrid_graph_vector import visualize_vector_query
        return visualize_vector_query(self.vectorstore, question, k)


if __name__ == "__main__":
    # Example usage - will use environment variables if available
    enhanced_graphrag = EnhancedGraphRAG()
    
    # Process files with full enhancement
    asyncio.run(enhanced_graphrag.process_files())
    
    # Show document statistics
    stats = enhanced_graphrag.get_document_stats()
    print("\nDocument Statistics:")
    print(f"Total documents: {stats.get('total_documents', 0)}")
    print(f"Documents with keywords: {stats.get('documents_with_keywords', 0)}")
    print(f"Documents with graph edges: {stats.get('documents_with_graph_edges', 0)}")
    print(f"Element types: {stats.get('element_types', {})}")
    
    # Example query
    question = "What are the key concepts discussed in this document?"
    enhanced_graphrag.query(question)
