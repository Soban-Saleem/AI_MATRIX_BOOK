import os
import sys
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import uuid

# Load environment variables
load_dotenv()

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

    # Initialize Qdrant client
    print("Connecting to Qdrant...")
    client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
    
    # Collection name
    collection_name = "ai_book"
    
    try:
        # Delete existing collection if it exists
        try:
            client.delete_collection(collection_name=collection_name)
            print("Deleted existing collection.")
        except Exception as e:
            print(f"No existing collection to delete (this is normal): {e}")
        
        # Get embedding dimension
        sample_embedding = embeddings.embed_query("test")
        vector_size = len(sample_embedding)
        print(f"Vector dimension: {vector_size}")
        
        # Create new collection
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
        print(f"Created collection: {collection_name}")
        
        # Prepare points for insertion
        print("Generating embeddings and preparing points...")
        points = []
        for i, doc in enumerate(docs):
            # Generate embedding for the document
            embedding = embeddings.embed_query(doc.page_content)
            
            # Create point
            point = PointStruct(
                id=str(uuid.uuid4()),  # Generate unique ID
                vector=embedding,
                payload={
                    "page_content": doc.page_content,
                    "source": doc.metadata.get("source", "unknown"),
                    "chunk_id": i
                }
            )
            points.append(point)
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(docs)} documents...")
        
        # Upload points to Qdrant
        print("Uploading points to Qdrant...")
        client.upsert(
            collection_name=collection_name,
            points=points
        )
        
        # Verify the upload
        info = client.get_collection(collection_name=collection_name)
        print(f"✅ Successfully uploaded {info.points_count} points to collection '{collection_name}'")
        print("Book content has been successfully loaded into Qdrant.")
        
    except Exception as e:
        print(f"Error uploading to Qdrant: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    load_and_index_book()