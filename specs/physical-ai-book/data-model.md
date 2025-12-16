# Data Model: Physical AI & Humanoid Robotics Book + RAG Chatbot

## Book Content Entities

### Chapter
- **Fields**:
  - id: string (unique identifier)
  - title: string (chapter title)
  - module: string (module identifier: "module-1-ros2", "module-2-digital-twin", etc.)
  - content: string (Markdown content)
  - objectives: array of strings (learning objectives)
  - code_examples: array of objects (code example blocks)
  - diagrams: array of strings (diagram references)
  - workflows: array of objects (practical workflow steps)
  - created_at: datetime
  - updated_at: datetime
  - version: string

- **Validation Rules**:
  - title must be 5-100 characters
  - module must be one of the four defined syllabus modules
  - content must follow Docusaurus Markdown format
  - objectives must contain at least 2 items

### Module
- **Fields**:
  - id: string (module identifier)
  - title: string (module title)
  - description: string (module description)
  - chapters: array of Chapter IDs
  - prerequisites: array of strings (required knowledge)
  - learning_outcomes: array of strings (what students will learn)

### CodeExample
- **Fields**:
  - id: string (unique identifier)
  - language: string (programming language)
  - code: string (the actual code)
  - description: string (explanation of the code)
  - chapter_id: string (reference to parent chapter)
  - verified: boolean (whether code has been tested)
  - verification_date: datetime

## RAG System Entities

### DocumentChunk
- **Fields**:
  - id: string (unique identifier)
  - content: string (text chunk content)
  - embedding: array of floats (vector embedding)
  - source_document_id: string (reference to original document)
  - source_chapter_id: string (reference to chapter)
  - chunk_index: number (position in document)
  - created_at: datetime

- **Validation Rules**:
  - content must be between 100-2000 characters
  - embedding must be a valid vector representation
  - source_document_id and source_chapter_id must exist

### DocumentMetadata
- **Fields**:
  - id: string (unique identifier)
  - source_type: string (e.g., "book_chapter", "code_example", "diagram_caption")
  - source_id: string (ID of the source entity)
  - title: string (title of the source)
  - tags: array of strings (relevant tags)
  - created_at: datetime
  - updated_at: datetime

### ChatSession
- **Fields**:
  - id: string (unique identifier)
  - user_id: string (user identifier)
  - created_at: datetime
  - updated_at: datetime
  - messages: array of Message objects

### Message
- **Fields**:
  - id: string (unique identifier)
  - session_id: string (reference to chat session)
  - role: string ("user" or "assistant")
  - content: string (message content)
  - timestamp: datetime
  - sources: array of strings (source references for assistant responses)

## Relationships
- Module contains many Chapters
- Chapter contains many CodeExamples
- Chapter generates many DocumentChunks (for RAG)
- DocumentChunk references DocumentMetadata
- ChatSession contains many Messages
- Message references source documents for verification