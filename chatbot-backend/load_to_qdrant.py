import os
import sys
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Qdrant

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

def load_and_index_book():
    print("Starting Qdrant indexing process...")
    
    # Get the Qdrant credentials from the environment variables
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")

    if not qdrant_url or not qdrant_api_key:
        print("Error: QDRANT_URL or QDRANT_API_KEY not found in environment variables.")
        return

    # Define the docs directory relative to this script
    docs_dir = os.path.join(os.path.dirname(__file__), '../docs')
    
    print(f"Loading documents from: {docs_dir}")

    # Load the book's content from the docs directory
    loader = DirectoryLoader(docs_dir, glob="**/*.md")
    documents = loader.load()
    
    if not documents:
        print("No documents found to index.")
        return

    print(f"Loaded {len(documents)} documents.")

    # Split the documents into smaller chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
    docs = text_splitter.split_documents(documents)
    
    print(f"Split into {len(docs)} chunks.")

    # Create the embeddings
    print("Initializing embeddings model...")
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    # Create the Qdrant vector store
    print("Uploading to Qdrant...")
    try:
        # Initialize Qdrant client to handle collection management
        from qdrant_client import QdrantClient
        client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        
        # Recreate collection if force_recreate is needed
        try:
            client.delete_collection(collection_name="ai_book")
            print("Deleted existing collection.")
        except Exception:
            pass # Collection might not exist

        # Create Qdrant vector store using from_documents which handles collection creation
        qdrant = Qdrant.from_documents(
            docs,
            embeddings,
            url=qdrant_url,
            api_key=qdrant_api_key,
            collection_name="ai_book",
            force_recreate=True,
        )
        print("Book content has been successfully loaded into Qdrant.")
    except Exception as e:
        print(f"Error uploading to Qdrant: {e}")

if __name__ == "__main__":
    load_and_index_book()