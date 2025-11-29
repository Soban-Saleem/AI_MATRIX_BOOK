import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from langchain_community.vectorstores import Qdrant
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
# RetrievalQA not needed - using direct search instead
from qdrant_client import QdrantClient
from langchain_core.prompts import PromptTemplate

# Load environment variables
load_dotenv()

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# Initialize Qdrant Client
qdrant_url = os.getenv("QDRANT_URL")
qdrant_api_key = os.getenv("QDRANT_API_KEY")

# Ensure credentials are present
if not qdrant_url:
    print("Warning: QDRANT_URL not set")
if not qdrant_api_key:
    print("Warning: QDRANT_API_KEY not set")

client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)

# Initialize Embeddings (Must match the one used for loading data)
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

# Initialize Vector Store - with error handling
try:
    qdrant = Qdrant(
        client=client,
        collection_name="ai_book",
        embeddings=embeddings,
    )
    print("✅ Qdrant vector store initialized")
except Exception as e:
    print(f"⚠️ Qdrant vector store failed: {e}")
    qdrant = None

# Initialize LLM
# Using ChatGoogleGenerativeAI. Ensure GOOGLE_API_KEY is set in .env
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Create a prompt template for the LLM
prompt_template = """
Use the following pieces of context to answer the question at the end.
If you don't know the answer, just say that you don't know, don't try to make up an answer.

{context}

Question: {question}
Helpful Answer:"""
QA_PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        query = request.message
        print(f"Received query: {query}")
        
        # Search Qdrant for relevant documents directly
        print("Searching Qdrant...")
        if qdrant is None:
            return {
                "reply": "The knowledge base is not available. Please make sure the Qdrant vector database is properly configured and the book content has been indexed.",
                "sources": []
            }
        try:
            search_results = qdrant.similarity_search_with_score(query, k=3)
        except Exception as e:
            print(f"Qdrant search failed: {e}")
            # Fallback: Use LLM directly without RAG
            response = llm.invoke(f"Answer this question about philosophy of mind based on general knowledge: {query}")
            return {
                "reply": response.content + "\n\n(Note: Answered using general AI knowledge as the book database is not available)",
                "sources": ["AI General Knowledge"]
            }
        print(f"Found {len(search_results)} results")
        
        # If no results, provide a fallback response
        if not search_results:
            return {
                "reply": "I don't have enough information in my knowledge base to answer that question. Please make sure the book content has been indexed.",
                "sources": []
            }
        
        # 3. Format the context for the LLM
        context = "\n".join([doc.page_content for doc, score in search_results])
        sources = list(set([os.path.basename(doc.metadata.get('source', 'unknown')) for doc, score in search_results]))
        print(f"Context length: {len(context)}, Sources: {sources}")

        # 4. Generate the response using the LLM
        print("Generating response with LLM...")
        prompt = QA_PROMPT.format(context=context, question=query)
        response = llm.invoke(prompt)
        print(f"LLM response received")
        
        return {
            "reply": response.content,
            "sources": sources
        }
    except Exception as e:
        print(f"Error processing request: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)