from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import hashlib
import time
import logging
from dotenv import load_dotenv
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import re

# Set up logger
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Import services
from services.rag_service import rag_service
from services.db_service import db_service
from config import settings

# Initialize OpenAI client
from openai import OpenAI
client = OpenAI(api_key=settings.OPENAI_API_KEY)

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # If this isn't the last chunk, try to break at a sentence boundary
        if end < len(text):
            # Look for a sentence ending near the end
            temp_end = end
            while temp_end > start + chunk_size - overlap and temp_end < len(text):
                if text[temp_end] in '.!?':
                    end = temp_end + 1
                    break
                temp_end += 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Move start position forward, accounting for overlap
        start = end - overlap if end < len(text) else end

        # If no progress was made, break to avoid infinite loop
        if start <= end - chunk_size:
            start = end

    return chunks

def generate_embedding(text: str) -> list:
    """Generate embedding for text using OpenAI's API."""
    try:
        response = client.embeddings.create(
            input=text,
            model="text-embedding-ada-002"  # Using OpenAI's embedding model
        )
        return response.data[0].embedding
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise

# Initialize the rate limiter
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(
    title="Physical AI Book RAG API",
    description="API for Retrieval-Augmented Generation chatbot for the Physical AI & Humanoid Robotics book",
    version="1.0.0"
)

# Register the rate limit exception handler
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add security headers middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response

app.add_middleware(SecurityHeadersMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class DocumentChunk(BaseModel):
    id: str
    content: str
    embedding: List[float]
    source_document_id: str
    source_chapter_id: str
    chunk_index: int

class DocumentMetadata(BaseModel):
    id: str
    source_type: str
    source_id: str
    title: str
    tags: List[str]

class Message(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    timestamp: str
    sources: Optional[List[str]] = []

class ChatSession(BaseModel):
    id: str
    user_id: str
    created_at: str
    updated_at: str
    messages: List[Message]

class IngestRequest(BaseModel):
    source_type: str
    source_id: str
    content: str
    metadata: Dict[str, Any]

class QueryRequest(BaseModel):
    question: str
    session_id: str
    max_sources: Optional[int] = 3

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    session_id: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    services: Dict[str, str]

# Health check endpoint
@app.get("/api/health", response_model=HealthResponse)
@limiter.limit("100/minute")  # Rate limit health checks
async def health_check(request: Request):
    # In a real implementation, you would check actual service connectivity
    return HealthResponse(
        status="healthy",
        timestamp="2025-12-12T10:00:00Z",
        services={
            "qdrant": "connected",
            "neon": "connected",
            "openai": "connected"
        }
    )

@app.post("/api/ingest")
@limiter.limit("10/hour")  # Limit ingestion to prevent abuse
async def ingest_content(request: IngestRequest, x_real_ip: str = None):
    """
    Ingest content into the RAG system.
    This endpoint processes the provided content, chunks it, generates embeddings,
    and stores it in Qdrant for retrieval.
    """
    # Add basic input validation
    if len(request.content) > 100000:  # Limit content size to 100KB
        raise HTTPException(status_code=400, detail="Content too large. Maximum size is 100KB.")

    if not request.source_type or not request.source_id:
        raise HTTPException(status_code=400, detail="source_type and source_id are required.")
    try:
        # Generate a unique document ID if not provided
        doc_id = request.metadata.get("id", f"doc_{int(time.time())}_{hashlib.md5(request.content.encode()).hexdigest()[:8]}")

        # Chunk the content
        chunks = chunk_text(request.content)

        # Process each chunk to generate embeddings and store in Qdrant
        chunk_data = []
        for i, chunk in enumerate(chunks):
            # Create a unique ID for this chunk
            chunk_id = hashlib.md5(f"{doc_id}_chunk_{i}".encode()).hexdigest()

            # Generate embedding for the chunk
            embedding = generate_embedding(chunk)

            chunk_info = {
                "id": chunk_id,
                "content": chunk,
                "embedding": embedding,
                "source_document_id": doc_id,
                "source_chapter_id": request.source_id,
                "chunk_index": i
            }

            chunk_data.append(chunk_info)

        # Store chunks in Qdrant
        success = await rag_service.store_document_chunks(chunk_data)

        if success:
            # Store metadata in Neon Postgres
            metadata = {
                "id": doc_id,
                "source_type": request.source_type,
                "source_id": request.source_id,
                "title": request.metadata.get("title", f"Document {doc_id}"),
                "tags": request.metadata.get("tags", [])
            }

            stored_id = await db_service.store_metadata(metadata)

            if stored_id:
                return {
                    "status": "success",
                    "message": "Content ingested successfully",
                    "document_id": doc_id,
                    "chunks_created": len(chunks)
                }
            else:
                # This is a partial success - content stored in Qdrant but metadata failed
                return {
                    "status": "partial_success",
                    "message": "Content stored in vector database but metadata storage failed",
                    "document_id": doc_id,
                    "chunks_created": len(chunks)
                }
        else:
            raise HTTPException(status_code=500, detail="Failed to store content in vector database")
    except Exception as e:
        logger.error(f"Error ingesting content: {e}")
        raise HTTPException(status_code=500, detail=f"Error ingesting content: {str(e)}")

async def get_session_context(session_id: str) -> str:
    """
    Retrieve the conversation context for a session.
    In a full implementation, this would fetch from a database.
    For this implementation, we'll simulate by returning an empty context
    or implement a simple in-memory store for demonstration.
    """
    # In a real implementation, this would fetch from the database
    # For demonstration, we'll use a simple approach
    try:
        # Fetch session history
        # Note: In this implementation, we're calling the function directly
        # In a full implementation with external API calls, you would use fetch
        history_response = await get_session_history(session_id)
        history = history_response["history"]

        # Build conversation context
        if history:
            context_parts = []
            for msg in history[-5:]:  # Use last 5 messages as context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                context_parts.append(f"{role.capitalize()}: {content}")

            return "\n".join(context_parts)
        else:
            return ""
    except:
        # If there's an error fetching history, return empty context
        return ""

@app.post("/api/query", response_model=QueryResponse)
@limiter.limit("30/minute")  # Rate limit queries per minute
async def query_rag(request: QueryRequest):
    """
    Process a query using the RAG system.
    This endpoint performs similarity search on the stored content and generates
    a response using the LLM, with proper source attribution and conversational context.
    """
    # Add input validation
    if not request.question or len(request.question.strip()) < 3:
        raise HTTPException(status_code=400, detail="Question must be at least 3 characters long.")

    if len(request.question) > 1000:  # Limit question length
        raise HTTPException(status_code=400, detail="Question too long. Maximum length is 1000 characters.")
    try:
        # Get conversational context
        conversation_context = await get_session_context(request.session_id)

        # Generate embedding for the query
        query_embedding = generate_embedding(request.question)

        # Search for similar chunks in Qdrant
        similar_chunks = await rag_service.search_similar_chunks(
            query_embedding,
            limit=request.max_sources or 3
        )

        if not similar_chunks:
            return QueryResponse(
                answer="I couldn't find any relevant information in the Physical AI book to answer your question. Please try rephrasing your question or ask about a different topic.",
                sources=[],
                session_id=request.session_id
            )

        # Prepare context from the retrieved chunks
        context_parts = []
        sources = []

        for chunk in similar_chunks:
            context_parts.append(chunk["content"])

            # Get metadata for the source
            metadata = await db_service.get_metadata(chunk["source_document_id"])
            if metadata:
                source_info = {
                    "document_id": chunk["source_document_id"],
                    "chapter": metadata.get("title", "Unknown Chapter"),
                    "module": metadata.get("source_type", "Unknown Module"),
                    "relevance_score": chunk["relevance_score"],
                    "content_preview": chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"]
                }
            else:
                source_info = {
                    "document_id": chunk["source_document_id"],
                    "chapter": chunk["source_chapter_id"],
                    "module": "Unknown Module",
                    "relevance_score": chunk["relevance_score"],
                    "content_preview": chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"]
                }

            sources.append(source_info)

        # Combine the retrieved context
        retrieved_context = "\n\n".join(context_parts)

        # Create a prompt for the LLM that includes the conversation history, retrieved context, and the user's question
        if conversation_context:
            prompt = f"""
            You are an expert assistant for the Physical AI & Humanoid Robotics book.
            Use the following information to answer the user's question:

            Previous conversation:
            {conversation_context}

            Relevant context from the book:
            {retrieved_context}

            User's current question: {request.question}

            Please provide a comprehensive answer based on the context, maintain the conversational flow, and cite the sources appropriately.
            """
        else:
            prompt = f"""
            You are an expert assistant for the Physical AI & Humanoid Robotics book.
            Use the following context to answer the user's question.
            If the context doesn't contain enough information to answer the question,
            say so and suggest related topics from the book.

            Context:
            {retrieved_context}

            User's question: {request.question}

            Please provide a comprehensive answer based on the context, and cite the sources appropriately.
            """

        # Generate response using OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # You could also use gpt-4 if preferred
            messages=[
                {"role": "system", "content": "You are an expert assistant for the Physical AI & Humanoid Robotics book. Your responses must be based ONLY on the provided context. Do not make up, infer, or assume any information not explicitly present in the context. If the context doesn't contain sufficient information to answer the question, clearly state that the information is not available in the provided content. Always cite your sources and maintain factual accuracy above all else."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,  # Very low temperature for more consistent, factual responses
            max_tokens=1000
        )

        # Extract the answer from the response
        answer = response.choices[0].message.content

        return QueryResponse(
            answer=answer,
            sources=sources,
            session_id=request.session_id
        )
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

# Session management endpoints
@app.post("/api/session")
@limiter.limit("20/minute")  # Rate limit session creation
async def create_session():
    """
    Create a new chat session.
    """
    import uuid
    from datetime import datetime

    session_id = str(uuid.uuid4())
    created_at = datetime.utcnow().isoformat() + "Z"

    # In a full implementation, you would store session info in the database
    # For now, we'll just return the session info
    return {
        "session_id": session_id,
        "created_at": created_at,
        "status": "active"
    }

@app.get("/api/session/{session_id}/history")
@limiter.limit("50/minute")  # Rate limit history requests
async def get_session_history(session_id: str):
    """
    Retrieve the chat history for a specific session.
    In a full implementation, this would fetch from a database.
    """
    # In a real implementation, this would retrieve session history from the database
    # For now, we return an empty history as we don't have persistent storage implemented
    return {
        "session_id": session_id,
        "history": []
    }

@app.post("/api/session/{session_id}/message")
@limiter.limit("60/minute")  # Rate limit message additions
async def add_message_to_session(session_id: str, message: Message):
    """
    Add a message to a specific session.
    """
    # In a real implementation, this would store the message in the database
    # For now, we'll just return the message as received
    return {
        "status": "success",
        "message_id": message.id,
        "session_id": session_id
    }

@app.delete("/api/session/{session_id}")
@limiter.limit("10/minute")  # Rate limit session deletion
async def delete_session(session_id: str):
    """
    Delete a specific session and its history.
    """
    # In a real implementation, this would delete the session from the database
    return {
        "status": "success",
        "session_id": session_id,
        "message": "Session deleted"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)