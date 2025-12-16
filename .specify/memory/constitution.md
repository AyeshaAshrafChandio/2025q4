<!--
Sync Impact Report:
- Version change: N/A → 1.0.0
- Modified principles: N/A (new constitution)
- Added sections: All principles and sections for Physical AI & Humanoid Robotics Book + RAG Chatbot
- Removed sections: N/A
- Templates requiring updates: N/A
- Follow-up TODOs: None
-->

# Physical AI & Humanoid Robotics Book + RAG Chatbot Constitution

## Core Principles

### Technical Accuracy & Verified Code
All content and code examples must maintain the highest technical accuracy, specifically for ROS 2, Gazebo, Unity, Isaac, and VLA frameworks. Code samples must be verified and tested with official SDKs and documentation. No experimental or unverified code should be included without explicit warning.

### Spec-Driven Development & Docusaurus Integration
All development follows Spec-Kit Plus methodologies with Docusaurus as the primary documentation platform. Every feature must have a corresponding specification before implementation. The book must be fully compatible with GitHub Pages deployment and follow Docusaurus best practices.

### Zero Hallucinations & Source Verification
The RAG chatbot must answer strictly from book content without generating hallucinated responses. All information retrieval must be traceable to specific book sections. External knowledge should not be incorporated without explicit documentation and citation.

### Structured Educational Content
Each chapter must follow a consistent structure: clear learning objectives, technical diagrams, verified code examples, and practical workflows. Content must be designed for AI/robotics students with appropriate complexity progression and clear explanations.

### Modern Technology Stack Compliance
All integrations must use the latest stable SDK versions for ROS 2 (rclpy, Python), FastAPI, OpenAI Agents/ChatKit, Qdrant Cloud (vectors), and Neon Postgres (metadata). Code must follow current best practices and security standards.

### Syllabus Module Focus
Content development must strictly adhere to the defined syllabus modules: (1) ROS 2 fundamentals + URDF, (2) Gazebo/Unity digital twin, (3) NVIDIA Isaac Sim/Isaac ROS/Nav2, (4) VLA: Whisper + LLM planning. No additional topics should be included without explicit approval.

## Additional Constraints

### Deployment & Infrastructure
The book must be fully compatible with Spec-Kit Plus and deployable via GitHub Pages. The RAG system must use Qdrant Cloud for vector storage and Neon Postgres for metadata. All infrastructure components must be documented with deployment scripts.

### Technology Standards
All code examples must be in Python for ROS 2 integration, with TypeScript/JavaScript for frontend components. IEEE citation standards must be followed where appropriate. All code must be compatible with the latest LTS versions of required frameworks.

### Content Scope
The book and RAG system must only cover the four defined syllabus modules. No additional topics outside these modules should be included to maintain focus and manage project scope effectively.

## Development Workflow

### Content Creation Process
Each chapter must follow: specification → objectives definition → diagram creation → verified code examples → workflow documentation → peer review → integration. All content must be reviewed by domain experts before publication.

### Testing Requirements
All code examples must be tested in the target environments (ROS 2, Gazebo, Unity, Isaac Sim). The RAG chatbot must be tested for accuracy, response time, and proper source attribution. Integration tests must verify end-to-end functionality.

### Quality Gates
All pull requests must pass technical accuracy verification, code testing, documentation completeness, and compliance with the defined syllabus modules. No changes that introduce hallucinations or inaccurate technical information will be accepted.

## Governance

This constitution supersedes all other development practices for the Physical AI & Humanoid Robotics Book + RAG Chatbot project. All project decisions must align with these principles. Amendments to this constitution require explicit approval from the technical steering committee and must maintain the core commitment to technical accuracy and educational quality.

All pull requests and code reviews must verify compliance with these principles. Changes that compromise technical accuracy, introduce hallucinations, or deviate from the defined syllabus modules must be rejected.

**Version**: 1.0.0 | **Ratified**: 2025-12-12 | **Last Amended**: 2025-12-12
