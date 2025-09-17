# Environment Setup Guide

## Overview

This Enhanced GraphRAG system combines multiple cutting-edge technologies for intelligent document processing and retrieval:

- **Unstructured API** - Advanced document partitioning and element extraction
- **KeyBERT** - Keyword extraction and metadata enrichment  
- **DataStax AstraDB** - Scalable vector database for document storage
- **LangChain Graph Retriever** - Hybrid vector + graph retrieval
- **OpenAI** - Embeddings and LLM responses

## Prerequisites

- **Python 3.10+** (required by pyproject.toml)
- **UV Package Manager** (recommended) or pip
- **API Keys** for all required services (see below)

## Installation

### Option 1: Using UV (Recommended)
```bash
# Install UV if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <repository-url>
cd GraphRAG-With-Unstructured-from-DataStax

# Install dependencies
uv sync
```

### Option 2: Using pip
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .
```

## Required Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# AstraDB Configuration (REQUIRED)
ASTRA_DB_APPLICATION_TOKEN=your_astra_db_token_here
ASTRA_DB_API_ENDPOINT=https://your-database-id-your-region.apps.astra.datastax.com
ASTRA_DB_COLLECTION_NAME=enhanced_graphrag
ASTRA_DB_KEYSPACE=your_namespace_here

# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=your_openai_api_key_here

# Unstructured Configuration (REQUIRED)
UNSTRUCTURED_API_KEY=your_unstructured_api_key_here

# Optional: Custom Configuration
EMBEDDING_MODEL=text-embedding-3-large
SAVE_DIR=./output/enhanced_data/
```

## Critical: Authentication Required

**All three API keys are REQUIRED** for the application to work:
- **AstraDB**: For vector storage and retrieval
- **OpenAI**: For embeddings and LLM responses  
- **Unstructured**: For document processing

## How to Get These Values

### AstraDB
1. Go to [AstraDB Console](https://astra.datastax.com/)
2. Create a new database or use existing one
3. Get your **Application Token** from the "Connect" tab
4. Get your **API Endpoint** from the "Connect" tab
5. Set your **Namespace** (default is usually "default_keyspace")

### OpenAI
1. Go to [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key value

### Unstructured
1. Go to [Unstructured Platform](https://unstructured.io/)
2. Sign up and get your API key
3. Copy the key value

## Dependencies

The system uses the following key libraries:

### Core Dependencies
- `unstructured-client>=0.34.0` - Document processing API
- `langchain-astradb>=0.6.0` - AstraDB vector store integration
- `langchain-openai>=0.3.0` - OpenAI embeddings and LLM
- `langchain-community>=0.3.0` - Community integrations
- `langchain-graph-retriever[all]>=0.1.0` - Graph retrieval capabilities
- `keybert>=0.8.0` - Keyword extraction
- `astrapy>=2.0,<3.0` - AstraDB Python client

### Visualization & Utilities
- `pyvis>=0.3.0` - Graph visualization
- `unstructured[pdf]>=0.18.0` - PDF processing support
- `python-dotenv>=1.0.0` - Environment variable management

## Key Features

### 1. Document Processing
- **Unstructured API Integration**: Advanced document partitioning
- **Multi-format Support**: PDF, TXT, and other document types
- **Element Extraction**: Headers, paragraphs, lists, tables, etc.

### 2. Keyword Extraction & Enrichment
- **KeyBERT Integration**: Automatic keyword extraction
- **Metadata Enrichment**: Semantic keywords for better retrieval
- **Document Understanding**: Enhanced document comprehension

### 3. Graph Structure
- **Document Relationships**: Parent-child connections
- **Element Linking**: Hierarchical document structure
- **Graph Traversal**: Follow document relationships

### 4. Hybrid Retrieval
- **Vector Search**: Semantic similarity matching
- **Graph Traversal**: Relationship-based retrieval
- **Combined Results**: Best of both approaches

### 5. Query Capabilities
- **Natural Language Queries**: Ask questions in plain English
- **Interactive Mode**: Real-time question answering
- **Visualization Support**: Graph and document visualization
- **Multiple Query Types**: Vector-only, hybrid, and custom queries

## Usage Examples

### Basic Usage
```python
from enhanced_graphrag import EnhancedGraphRAG

# Initialize (reads from .env automatically)
enhanced_graphrag = EnhancedGraphRAG()

# Process documents
await enhanced_graphrag.process_files(["your_file.pdf"])

# Query with hybrid search
answer = enhanced_graphrag.query("What are the key concepts?")

# Interactive mode
enhanced_graphrag.interactive_query()
```

### Advanced Querying
```python
# Vector-only search
response, docs = enhanced_graphrag.visualize_vector_query("Your question", k=5)

# Hybrid graph search
response, docs = enhanced_graphrag.visualize_hybrid_query("Your question", k=10, depth=2)

# Get document statistics
stats = enhanced_graphrag.get_document_stats()
```

### Visualization
```python
# Get documents for visualization
vector_results = enhanced_graphrag.visualize_vector_query("What is dynamic table", k=4)
graph_results = enhanced_graphrag.visualize_hybrid_query("What is dynamic table", k=4, depth=2)

# Use with visualization tools
visualize(vector_results[1])  # Pass the documents
```

## File Structure

```
├── enhanced_graphrag.py          # Main Enhanced GraphRAG class
├── query_hybrid_graph_vector.py  # Query and retrieval functions
├── connect_to_database.py        # Database connection utilities
├── load_keybert_to_astradb.py    # KeyBERT data loader
├── input/                        # Place your documents here
├── output/                       # Processed data output
├── .env                         # Environment variables (create this)
├── env.template                 # Environment template
└── pyproject.toml              # Dependencies and project config
```

## Troubleshooting

### Common Issues

1. **Missing Environment Variables**
   - Ensure all required variables are set in `.env`
   - Check that `.env` file is in the project root

2. **AstraDB Connection Issues**
   - Verify your API endpoint and token
   - Check that your database is active
   - Ensure the collection name is unique

3. **OpenAI API Issues**
   - Verify your API key is valid
   - Check your OpenAI account has sufficient credits

4. **Unstructured API Issues**
   - Verify your API key is valid
   - Check your account has sufficient credits

### Getting Help

- Check the logs for specific error messages
- Verify all API keys are correctly set
- Ensure all dependencies are installed
- Check the `Enhanced_GraphRAG_Demo.ipynb` for examples

## Security Notes

- **Never commit your `.env` file** to version control
- The `.env` file is already in `.gitignore`
- Use the `env.template` file as a reference
- Keep your API keys secure and rotate them regularly

## Next Steps

1. **Add Documents**: Place your documents in the `input/` directory
2. **Run Processing**: Use `enhanced_graphrag.process_files()`
3. **Start Querying**: Try the interactive query mode
4. **Explore Features**: Check out the demo notebook
5. **Customize**: Modify parameters for your use case

## Support

For issues and questions:
- Check the demo notebook for examples
- Review the README.md for detailed usage
- Examine the source code for implementation details