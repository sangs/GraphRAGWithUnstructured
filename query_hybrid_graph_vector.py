from langchain.prompts import ChatPromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser 
from graph_retriever.strategies import Eager
from langchain_graph_retriever import GraphRetriever

llm = ChatOpenAI(temperature=1, model_name="gpt-4-turbo-2024-04-09")
MODEL = llm

prompt = ChatPromptTemplate.from_template("""
You are an specialist in artificial intelligence. Your role is to answer questions accurately based on the provided context. If the context does not contain enough information, respond by stating that the context doesn't allow you to answer the question.
Here is the context: {context}
Based on the context above, answer this question: {question}""")

VECTOR_ANSWER_PROMPT = ChatPromptTemplate.from_template("""
You are an specialist in artificial intelligence. Your role is to answer questions accurately based on the provided documents. If the documents do not contain enough information, respond by stating that the documents don't allow you to answer the question.
Here are the documents: {documents}
Based on the documents above, answer this question: {question}""")

def format_docs(docs): 
    return "\n\n".join(doc.page_content for doc in docs)


def query_vector(store, question):
    """Query using vector search only (no graph traversal)"""
    VECTOR_CHAIN = (
        {
            "question": RunnablePassthrough(),
            "documents": (store.as_retriever(search_kwargs={"k": 10}) | format_docs),
        }
        | VECTOR_ANSWER_PROMPT
        | llm
        | StrOutputParser()
    )

    result = VECTOR_CHAIN.invoke(question)
    # Ensure we only get the text content, not metadata
    if hasattr(result, 'content'):
        result = result.content
    elif isinstance(result, str):
        result = result
    else:
        result = str(result)
    
    print(result)
    return result


def visualize_vector_query(store, question, k=10):
    """Query using vector search only and return both result and documents"""
    # Get documents first
    retriever = store.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(question)
    
    VECTOR_CHAIN = (
        {
            "question": RunnablePassthrough(),
            "documents": lambda x: format_docs(docs),
        }
        | VECTOR_ANSWER_PROMPT
        | llm
        | StrOutputParser()
    )

    result = VECTOR_CHAIN.invoke(question)
    # Ensure we only get the text content, not metadata
    if hasattr(result, 'content'):
        result = result.content
    elif isinstance(result, str):
        result = result
    else:
        result = str(result)
    
    print(result)
    return result, docs


def query_hybrid_graph_vector(vectorstore, question):
    # Get keywords from documents to use as edges
    keywords = search_documents_with_keywords(vectorstore, n=10)
    
    # Construct EdgeSpec objects for GraphRetriever
    if keywords:
        # Create edge specifications that connect keywords to keywords
        # This allows documents with similar keywords to be connected
        edges = [("keywords", "keywords")]
        print(f"Using keywords-based edges: {edges}")
        print(f"Available keywords: {keywords[:10]}...")
    else:
        # Fallback to default edges using metadata fields
        edges = [("keywords", "keywords")]
        print("No keywords found, using default keyword-based edges")
   
    retriever = GraphRetriever(
        store = vectorstore,
        edges = edges, 
        strategy = Eager(start_k=3,
                     select_k=10,
                     adjacent_k=2,
                     max_depth=6), # max_depth of graph traversal; 0 is no traversal at all
    )

    def get_context_and_question(input_dict):
        # Get documents from retriever
        docs = retriever.invoke(input_dict["question"])
        # Format documents
        context = format_docs(docs)
        return {"context": context, "question": input_dict["question"]}

    chain = (
        get_context_and_question
        | prompt
        | llm
        | StrOutputParser()
    )

    resp = chain.invoke({"question": question})
    print(resp)
    return resp


def visualize_hybrid_query(vectorstore, question, k=10, depth=6):
    # Get keywords from documents to use as edges
    keywords = search_documents_with_keywords(vectorstore, n=10)
    
    # Construct EdgeSpec objects for GraphRetriever
    if keywords:
        # Create edge specifications that connect keywords to keywords
        # This allows documents with similar keywords to be connected
        edges = [("keywords", "keywords")]
        print(f"Using keywords-based edges: {edges}")
        print(f"Available keywords: {keywords[:10]}...")
    else:
        # Fallback to default edges using metadata fields
        edges = [("keywords", "keywords")]
        print("No keywords found, using default keyword-based edges")
   
    retriever = GraphRetriever(
        store = vectorstore,
        edges = edges, 
        strategy = Eager(start_k=k,
                     select_k=k,
                     adjacent_k=k,
                     max_depth=depth), # max_depth of graph traversal; 0 is no traversal at all
    )

    def get_context_and_question(input_dict):
        # Get documents from retriever
        docs = retriever.invoke(input_dict["question"])
        # Format documents
        context = format_docs(docs)
        return {"context": context, "question": input_dict["question"], "docs": docs}

    chain = (
        get_context_and_question
        | prompt
        | llm
        | StrOutputParser()
    )

    # Get documents first
    docs = retriever.invoke(question)
    
    # Get the response
    resp = chain.invoke({"question": question})
    print(resp)
    
    return resp, docs


def interactive_vectorquery(vectorstore):
    """Interactive function to query the vectorstore with user input"""
    print("Interactive Vector Query Interface")
    print("Type 'quit' or 'exit' to stop")
    print("-" * 50)
    

    while True:
        question = input("\nEnter your question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break

        if not question:
            print("Please enter a valid question.")
            continue
            
        try:
            print(f"\nProcessing question: {question}")
            print("-" * 30)
            answer = query_vector(vectorstore, question)
            print("-" * 30)
        except Exception as e:
            print(f"Error processing question: {e}")


def interactive_query(vectorstore):
    """Interactive function to query the vectorstore with user input"""
    print("Interactive GraphRAG Query Interface")
    print("Type 'quit' or 'exit' to stop")
    print("-" * 50)
    
    while True:
        question = input("\nEnter your question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
            
        if not question:
            print("Please enter a valid question.")
            continue
            
        try:
            print(f"\nProcessing question: {question}")
            print("-" * 30)
            answer = query_hybrid_graph_vector(vectorstore, question)
            print("-" * 30)
        except Exception as e:
            print(f"Error processing question: {e}")


def demo_query(vectorstore, question="How does Graph RAG work?"):
    """Demo function with a default question"""
    print(f"Demo Query: {question}")
    print("-" * 50)
    return query_hybrid_graph_vector(vectorstore, question)


def search_documents_with_keywords(vectorstore, n=5):
    """Search for documents with specific metadata keywords and return a list of unique keywords"""
    try:
        # Search for documents with specific metadata
        docs_with_keywords = vectorstore.metadata_search(
            filter={"keywords": {"$exists": True}}, 
            n=n
        )
        
        print(f"Found {len(docs_with_keywords)} documents with keywords:")
        
        # Collect all unique keywords from the documents
        all_keywords = set()
        for i, doc in enumerate(docs_with_keywords[:3]):
            print(f"\nDocument {i+1}:")
            print(f"  ID: {doc.id}")
            print(f"  Type: {doc.metadata.get('element_type', 'unknown')}")
            keywords = doc.metadata.get('keywords', [])
            print(f"  Keywords: {keywords[:5]}")
            print(f"  Has graph edges: {'graph_edges' in doc.metadata}")
            print(f"  Content preview: {doc.page_content[:100]}...")
            
            # Add keywords to the set
            if isinstance(keywords, list):
                all_keywords.update(keywords)
        
        # Convert set to list and return
        keywords_list = list(all_keywords)
        print(f"\nExtracted {len(keywords_list)} unique keywords: {keywords_list[:10]}...")
        return keywords_list
            
    except Exception as e:
        print(f"Error searching documents: {e}")
        return []



if __name__ == "__main__":
    # This would need to be called with a vectorstore instance
    # Example: interactive_query(your_vectorstore)
    print("This module provides query functions for GraphRAG.")
    print("Use interactive_query(vectorstore) for interactive mode")
    print("Use demo_query(vectorstore, question) for single queries")