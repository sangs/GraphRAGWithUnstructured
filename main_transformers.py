import asyncio
import os
import json
import unstructured_client
from unstructured_client.models import shared, errors

from langchain_graph_retriever.transformers.keybert import KeyBERTTransformer
from langchain_core.documents.base import Document

client = unstructured_client.UnstructuredClient(
    api_key_auth="hTbZblRLU3faooxeW0P38eUULzOawe"
)

async def partition_file_via_api(filename):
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

async def process_file_and_save_result(input_filename, output_dir):
    elements = await partition_file_via_api(input_filename)

    if elements:
        results_name = f"{os.path.basename(input_filename)}.json"
        output_filename = os.path.join(output_dir, results_name)

        with open(output_filename, "w") as f:
            json.dump(elements, f)
    # Enrich metadata using a transformer
    enrich_meta_data(elements)

def load_filenames_in_directory(input_dir):
    filenames = []
    for root, _, files in os.walk(input_dir):
        for file in files:
            if not file.endswith('.json'):
                filenames.append(os.path.join(root, file))

    return filenames

async def process_files():
    # Initialize with either a directory name, to process everything in the dir,
    # or a comma-separated list of filepaths.
    input_dir = None   # "path/to/input/directory"
    input_files = "input/delayed-view-semantics-incremental-data-processing.txt" # "path/to/file,path/to/file,path/to/file"

    # Set to the directory for output json files. This dir 
    # will be created if needed.
    output_dir = "./output/"

    if input_dir:
        filenames = load_filenames_in_directory(input_dir)
    else:
        filenames = input_files.split(",")

    os.makedirs(output_dir, exist_ok=True)

    tasks = []
    for filename in filenames:
        tasks.append(
            process_file_and_save_result(filename, output_dir)
        )

    await asyncio.gather(*tasks)

def enrich_meta_data(elements):
    # Convert elements to LangChain Documents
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
            # Skip this element and continue processing others
            continue
    
    # Now use KeyBERT transformer on LangChain Documents
    try:
        keybert = KeyBERTTransformer()
        keybert_docs = keybert.transform_documents(docs)
        
        for doc in keybert_docs:
            print(f"{doc.id}: {doc.metadata}")
    except Exception as e:
        print(f"Error in KeyBERT transformation: {e}")
        # Fallback: just print the original docs
        for doc in docs:
            print(f"{doc.id}: {doc.metadata}")

if __name__ == "__main__":
    asyncio.run(process_files())