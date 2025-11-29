#!/usr/bin/env python3
"""
Step 3: Fixed backend with proper Qdrant integration
This includes RAG functionality with fallback
"""

import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Import LLM and embeddings
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
# Document loaders not needed for server
from langchain_qdrant import Qdrant
from qdrant_client import QdrantClient

# Load environment variables
load_dotenv('../.env')

print("🚀 Starting Enhanced Chatbot with RAG (Step 3)")

app = FastAPI(title="Enhanced Chatbot with RAG - Step 3")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# Initialize components
google_api_key = os.getenv("GOOGLE_API_KEY")
qdrant_url = os.getenv("QDRANT_URL")
qdrant_api_key = os.getenv("QDRANT_API_KEY")

print(f"✅ Google API Key: {google_api_key[:10] if google_api_key else 'Missing'}...")
print(f"✅ Qdrant URL: {qdrant_url[:50] if qdrant_url else 'Missing'}...")

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0.7,
    max_tokens=500,  # Limit response length
    timeout=10,      # 10 second timeout
    google_api_key=google_api_key
)

# Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004",
    google_api_key=google_api_key
)

# Initialize Qdrant (with error handling)
qdrant_store = None
qdrant_client = None
try:
    if qdrant_url and qdrant_api_key:
        qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        qdrant_store = Qdrant(
            client=qdrant_client,
            collection_name="ai_book",
            embeddings=embeddings,
        )
        print("✅ Qdrant vector store initialized")
    else:
        print("⚠️  Qdrant credentials missing - using fallback mode")
except Exception as e:
    print(f"⚠️  Qdrant initialization failed: {e}")
    qdrant_store = None
    qdrant_client = None

@app.get("/health")
async def health():
    return {
        "status": "ok", 
        "step": "3 - Enhanced with RAG",
        "qdrant_available": qdrant_store is not None
    }

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        query = request.message
        print(f"📩 Received: {query}")
        
        # Use proper RAG with Qdrant vector search
        if qdrant_store and qdrant_client:
            try:
                print("🔍 Searching knowledge base...")
                # Use direct client search for better compatibility
                query_embedding = embeddings.embed_query(query)
                print(f"📊 Query embedding generated: {len(query_embedding)} dimensions")
                
                search_results = qdrant_client.query_points(
                    collection_name="ai_book",
                    query=query_embedding,
                    limit=3,
                    with_payload=True
                )
                print(f"🔎 Found {len(search_results.points)} search results")
                
                docs = []
                for result in search_results.points:
                    class SimpleDoc:
                        def __init__(self, content, metadata):
                            self.page_content = content
                            self.metadata = metadata
                    
                    docs.append(SimpleDoc(
                        result.payload["page_content"],
                        result.payload["metadata"]
                    ))
                
                if docs:
                    context = "\n".join([doc.page_content for doc in docs])
                    sources = [doc.metadata.get('source', 'Book Content') for doc in docs]
                    
                    prompt = f"""
                    You are an AI assistant for "The Philosophy of Mind" book. Answer ONLY based on the provided book content.
                    
                    Book Content: {context[:1000]}
                    
                    Question: {query}
                    
                    Rules:
                    - Only use information from the provided book content
                    - If the question isn't covered in the book content, say "I don't have information about that in this book"
                    - Keep answers to 2-3 paragraphs
                    - Always reference that this is from "The Philosophy of Mind" book
                    
                    Answer:
                    """
                    
                    response = llm.invoke(prompt)
                    print(f"✅ RAG response generated ({len(response.content)} chars)")
                    
                    return {
                        "reply": response.content,
                        "sources": sources,
                        "mode": "rag"
                    }
                
            except Exception as e:
                print(f"⚠️  RAG search failed: {e}")
        
        # No fallback - only answer from book content
        print("❌ No book content found for this query")
        
        return {
            "reply": "I can only answer questions based on 'The Philosophy of Mind' book content. Your question doesn't seem to be covered in the available book chapters. Please ask about topics like consciousness, the mind-body problem, qualia, or other philosophical concepts discussed in the book.",
            "sources": ["Book Content Only"],
            "mode": "book_only"
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🌐 Starting enhanced server on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")