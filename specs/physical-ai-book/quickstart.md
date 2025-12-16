# Quickstart: Physical AI & Humanoid Robotics Book + RAG Chatbot

## Prerequisites

- Node.js 18+ (for Docusaurus)
- Python 3.11+ (for ROS 2 and backend services)
- Git
- Access to OpenAI API (for ChatKit)
- Qdrant Cloud account (free tier sufficient)
- Neon Postgres account (serverless)

## Setup Development Environment

### 1. Clone and Initialize Repository
```bash
git clone <repository-url>
cd <repository-name>
cd website
npm install
```

### 2. Set Up Backend Services
```bash
# Navigate to backend directory (if separate) or create one
mkdir backend && cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install fastapi uvicorn python-dotenv openai
```

### 3. Configure Environment Variables
Create `.env` file in the backend directory:
```env
OPENAI_API_KEY=your_openai_api_key
QDRANT_URL=your_qdrant_cloud_url
QDRANT_API_KEY=your_qdrant_api_key
NEON_DATABASE_URL=your_neon_postgres_connection_string
```

## Running the Book Locally

### 1. Start Docusaurus Development Server
```bash
cd website
npm start
```
The book will be available at http://localhost:3000

### 2. Start Backend API (for RAG chatbot)
```bash
cd backend
uvicorn main:app --reload
```
The backend will be available at http://localhost:8000

## Content Creation Workflow

### 1. Create New Chapter
```bash
# In website/docs/module-1-ros2/ directory
touch new-chapter.md
```

### 2. Add Chapter to Sidebar
Edit `website/sidebars.ts` to include your new chapter in the navigation.

### 3. Add Code Examples
Use Docusaurus code blocks with appropriate language tags:
```python
import rclpy
from rclpy.node import Node

class MyNode(Node):
    def __init__(self):
        super().__init__('my_node')
        self.get_logger().info('Hello from ROS 2!')
```

### 4. Include Diagrams
Use Mermaid diagrams directly in Markdown:
```mermaid
graph TD
    A[ROS Node] --> B[Topic]
    B --> C[Subscriber]
    C --> D[Callback Function]
```

## RAG Chatbot Integration

### 1. Ingest Book Content
```bash
# POST request to backend to process book content
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '{
  "source_type": "book",
  "content": "Your book content here..."
}'
```

### 2. Query the Chatbot
```bash
# Query the RAG system
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{
  "question": "What are ROS 2 communication mechanisms?",
  "session_id": "unique-session-id"
}'
```

## Testing Strategy

### 1. Docusaurus Build Test
```bash
cd website
npm run build
```

### 2. Link and Sidebar Validation
```bash
npm run serve  # After build to test locally
```

### 3. Code Snippet Test
Test each code example in an appropriate ROS 2 environment:
```bash
# Example test for Python ROS 2 code
python3 -c "import rclpy; print('ROS 2 Python environment OK')"
```

### 4. Consistency Check
Verify all content adheres to the project constitution constraints:
- Technical accuracy
- Syllabus module adherence
- Zero hallucinations in RAG responses

## Deployment

### 1. GitHub Pages Deployment
The site will automatically deploy via GitHub Actions when changes are pushed to the main branch.

### 2. Backend Deployment
Deploy the FastAPI backend to your preferred cloud provider (AWS, GCP, Azure, or Vercel/Render for simpler deployment).

## Troubleshooting

### Common Issues:
- **Docusaurus build fails**: Check for syntax errors in Markdown files
- **Code examples don't run**: Verify ROS 2 environment is properly set up
- **RAG chatbot returns no results**: Ensure content has been properly ingested
- **Links broken**: Verify all internal links use Docusaurus link syntax

### Verification Commands:
```bash
# Check Docusaurus installation
cd website && npm ls @docusaurus/core

# Check Python environment
cd backend && python -c "import openai; print('OpenAI module available')"
```