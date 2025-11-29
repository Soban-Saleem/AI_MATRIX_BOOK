#!/usr/bin/env python3
"""Simple indexing for AI Matrix book content"""

import os
import glob
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
import uuid

load_dotenv('../.env')

def index_ai_matrix():
    print("🤖 Indexing 'The AI Matrix' book content...")
    
    # Initialize
    client = QdrantClient(
        url=os.getenv("QDRANT_URL"),
        api_key=os.getenv("QDRANT_API_KEY")
    )
    
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    # Load documents
    docs_path = "../docs"
    md_files = glob.glob(f"{docs_path}/*.md")
    
    all_documents = []
    for file_path in md_files:
        if file_path.endswith('.md'):
            try:
                loader = TextLoader(file_path, encoding='utf-8')
                docs = loader.load()
                all_documents.extend(docs)
                filename = os.path.basename(file_path)
                print(f"  📄 {filename}: {len(docs[0].page_content)} chars")
            except Exception as e:
                print(f"  ❌ Error loading {file_path}: {e}")
    
    print(f"✅ Loaded {len(all_documents)} documents")
    
    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        length_function=len
    )
    
    chunks = text_splitter.split_documents(all_documents)
    print(f"✅ Split into {len(chunks)} chunks")
    
    # Create collection
    collection_name = "ai_matrix_book"
    try:
        client.delete_collection(collection_name)
        print("🗑️ Deleted existing collection")
    except:
        print("ℹ️ No existing collection to delete")
    
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=768, distance=Distance.COSINE)
    )
    print("🏗️ Created new collection")
    
    # Index chunks
    points = []
    for i, chunk in enumerate(chunks):
        if i % 25 == 0:
            print(f"  📊 Processing chunk {i+1}/{len(chunks)}")
        
        embedding = embeddings.embed_query(chunk.page_content)
        
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload={
                "page_content": chunk.page_content,
                "metadata": {
                    "source": chunk.metadata.get("source", "unknown"),
                    "filename": os.path.basename(chunk.metadata.get("source", "unknown")),
                    "book": "The AI Matrix"
                }
            }
        )
        points.append(point)
        
        if len(points) >= 50:
            client.upsert(collection_name=collection_name, points=points)
            points = []
    
    if points:
        client.upsert(collection_name=collection_name, points=points)
    
    print("✅ Successfully indexed AI Matrix content!")
    
    # Test search
    print("🧪 Testing search...")
    test_query = "artificial intelligence matrix"
    query_embedding = embeddings.embed_query(test_query)
    
    results = client.search(
        collection_name=collection_name,
        query_vector=query_embedding,
        limit=3,
        with_payload=True
    )
    
    print(f"✅ Search test successful! Found {len(results)} results:")
    for i, result in enumerate(results):
        filename = result.payload["metadata"]["filename"]
        content_preview = result.payload["page_content"][:80] + "..."
        print(f"  {i+1}. {filename}: {content_preview}")

if __name__ == "__main__":
    index_ai_matrix()