# Latest working example of Unstructured and AstraDB 

https://datastax.github.io/graph-rag/examples/lazy-graph-rag/#using-lazy-graphrag-in-langchain

https://docs.datastax.com/en/astra-db-serverless/integrations/unstructured-io.html

https://colab.research.google.com/drive/1mKGg_FUQXRkGANqeQaXlDZGcoiBJVQSu#scrollTo=uUO9IeSkVscL


Why DataStax GraphRetriever?
https://datastax.github.io/graph-rag/?h=vector+nodes#example-langchain-retriever-combining-vector-and-graph-traversal


# Simple Traversal and visualization
https://datastax.github.io/graph-rag/guide/get-started/#simple-traversal


#Youtube of this code:
https://www.youtube.com/watch?v=0EogKNU_BPU

#Notebook version of this code to run in Colab: 
https://colab.research.google.com/github/Unstructured-IO/notebooks/blob/main/notebooks/Unstructured_Partition_Endpoint_Quickstart.ipynb

#Graph RAG with Unstructured and AstraDB
# Original: https://colab.research.google.com/drive/1Eq9trtE2FFG9KKXwvHBvUAtMJkhxVBtV?usp=sharing#scrollTo=1njv2rIbSAk9
# Copy: https://colab.research.google.com/drive/1J9Hbq8lii1HViJQh-1sFnpDzf1WAF516#scrollTo=Fw00Wd2BjdGw
uv pip install langchain_astradb langchain_openai langchain_community pyvis "unstructured[pdf]"


# Unstructured
unstructured-client: This is the official Unstructured Python SDK for using their API services (as shown in your original instructions)
unstructured[pdf]: This is for local PDF processing and other document types without needing the API

#GraphRAG Transformers:
https://datastax.github.io/graph-rag/guide/transformers/
pip install "langchain-graph-retriever[all]"

#Lazy GraphRAG using GraphRAG Transformer
https://datastax.github.io/graph-rag/examples/lazy-graph-rag/#create-documents-from-wikipedia-articles



#### Implementation


## Current State Analysis

At a high level:
1. **`main_transformers.py`** - Processes documents and enriches them with KeyBERT
2. **`graphrag_astradb.py`** - Handles AstraDB integration and graph operations
3. **`query_hybrid_graph_vector.py`** - Provides hybrid querying capabilities

## Integrate KeyBERT with AstraDB

## 🚀 **Complete Solution for KeyBERT + AstraDB Integration**


### **Option 1: Enhanced GraphRAG Pipeline (`enhanced_graphrag.py`)**
This is a complete, integrated solution that:
- ✅ Processes documents with Unstructured API
- ✅ Converts to LangChain Documents
- ✅ Enriches with KeyBERT keywords
- ✅ Stores in AstraDB with graph edges
- ✅ Provides hybrid querying capabilities

### **Option 2: Load Existing KeyBERT Data (`load_keybert_to_astradb.py`)**
This loads your existing KeyBERT-enriched JSON data into AstraDB.

## �� **How to Use**

### **For New Documents (Recommended):**
```python
from enhanced_graphrag import EnhancedGraphRAG

# Create enhanced GraphRAG instance
graphrag = EnhancedGraphRAG()

# Process files with full pipeline
await graphrag.process_files(["your_file.txt"])

# Query with hybrid search
answer = graphrag.query("What are the key concepts?")
```

### **For Existing KeyBERT Data:**
```python
# Run the loader script
python load_keybert_to_astradb.py
```

## 🔍 **Key Features**

### **1. KeyBERT Integration:**
- Automatically extracts keywords from documents
- Adds semantic metadata for better retrieval
- Enhances document understanding

### **2. Hybrid Querying:**
- **Graph Traversal**: Follows document relationships
- **Vector Search**: Semantic similarity matching
- **Combined Results**: Best of both approaches

### **3. GraphRAG Benefits:**
- **Hierarchical Relationships**: Parent-child document connections
- **Semantic Keywords**: KeyBERT-extracted key terms
- **Contextual Retrieval**: Better understanding of document structure

## �� **Usage Examples**

```python
# Initialize
enhanced_graphrag = EnhancedGraphRAG()

# Process documents
await enhanced_graphrag.process_files()

# Query with hybrid search
answer = enhanced_graphrag.query("What are the main findings?")

# Interactive mode
enhanced_graphrag.interactive_query()

# Get statistics
stats = enhanced_graphrag.get_document_stats()
```

## 🔧 **What This Gives You**

1. **Better Retrieval**: KeyBERT keywords + graph relationships
2. **Semantic Understanding**: Vector embeddings + keyword matching
3. **Contextual Answers**: Graph traversal finds related content
4. **Scalable Architecture**: Handles large document collections
5. **Interactive Querying**: Real-time question answering

The hybrid approach combines the best of both worlds: the semantic understanding of vector search with the structural relationships of graph traversal, enhanced by KeyBERT's keyword extraction!