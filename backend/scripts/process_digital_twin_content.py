"""
Script to process Digital Twin documentation content and store it in the RAG system.
This script reads the Digital Twin documentation files and converts them into
embeddings that can be stored in Qdrant for retrieval.
"""
import asyncio
import hashlib
import os
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from openai import OpenAI
from config import settings
from services.rag_service import rag_service
from services.db_service import db_service

client = OpenAI(api_key=settings.OPENAI_API_KEY)

async def read_document_content(file_path: str) -> str:
    """Read content from a documentation file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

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
    response = client.embeddings.create(
        input=text,
        model="text-embedding-ada-002"  # Using OpenAI's embedding model
    )
    return response.data[0].embedding

async def store_document_in_rag(doc_id: str, content: str, source_type: str, source_chapter: str):
    """Store document content in the RAG system."""
    # Chunk the content
    chunks = chunk_text(content)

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
            "source_chapter_id": source_chapter,
            "chunk_index": i
        }

        chunk_data.append(chunk_info)

    # Store chunks in Qdrant
    success = await rag_service.store_document_chunks(chunk_data)

    if success:
        print(f"Successfully stored {len(chunks)} chunks for document {doc_id}")

        # Store metadata in Neon Postgres
        metadata = {
            "id": doc_id,
            "source_type": source_type,
            "source_id": source_chapter,
            "title": source_chapter,
            "tags": ["digital_twin", "gazebo", "unity", "simulation", source_type]
        }

        stored_id = await db_service.store_metadata(metadata)
        if stored_id:
            print(f"Stored metadata for document {doc_id}")
        else:
            print(f"Failed to store metadata for document {doc_id}")
    else:
        print(f"Failed to store document {doc_id} in RAG system")

async def process_digital_twin_documentation():
    """Process all Digital Twin documentation files and store them in the RAG system."""
    print("Starting Digital Twin documentation processing...")

    # Connect to database
    await db_service.connect()

    # Define the Digital Twin documentation files to process
    docs_dir = Path("../../website/docs/module-2-digital-twin")  # Relative to backend directory

    digital_twin_files = [
        ("gazebo-simulation.md", "gazebo_simulation"),
        ("unity-integration.md", "unity_integration"),
        ("digital-twin-architecture.md", "digital_twin_architecture")
    ]

    for file_name, doc_type in digital_twin_files:
        file_path = docs_dir / file_name

        if file_path.exists():
            print(f"Processing {file_path}...")

            # Read the content
            content = await read_document_content(str(file_path))

            # Create a document ID based on the file name
            doc_id = f"digital_twin_{doc_type}_{hashlib.md5(content.encode()).hexdigest()[:8]}"

            # Store in RAG system
            await store_document_in_rag(doc_id, content, "documentation", doc_type)
        else:
            print(f"File {file_path} does not exist, skipping...")

    # Disconnect from database
    await db_service.disconnect()

    print("Digital Twin documentation processing completed!")

if __name__ == "__main__":
    asyncio.run(process_digital_twin_documentation())