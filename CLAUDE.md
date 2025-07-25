# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is Project Chimera, a multi-agent AI system designed to assist Tabletop Role-Playing Game (TTRPG) Game Masters (GMs) with world-building, content creation, and game management. The system uses a multi-agent architecture with specialized agents for different tasks.

## Architecture

- **Main Entry Point**: `main.py` - Orchestrates the multi-agent system
- **Agent System**: 
  - `OrchestratorAgent` - Routes user requests to appropriate specialized agents
  - `CardAgent` - Handles card generation and personal memory queries
  - `LoreMasterAgent` - Manages world-building and knowledge base
- **Chat System**: `ChatSession` - Manages conversations with LLMs, including context compression
- **Tools**: Memory and knowledge tools that allow agents to store and retrieve information
- **Persistence**: Uses ChromaDB for vector storage of memories and world knowledge

## Key Components

1. **Agents** (`agents/`): Each agent inherits from `BaseAgent` and implements a specialized `run()` method
2. **Tools** (`tools/`): Provide agents with capabilities to remember, recall, and manage knowledge
3. **Chat** (`chat/`): Manages conversation history and interaction with LLMs
4. **Persistence**: Uses ChromaDB vector database for long-term memory storage

## Development Commands

### Running the Application
```bash
python main.py
```

### Running Tests
```bash
# Set up test environment
# Add your GOOGLE_API_KEY to tests/test.env

# Run tests
python -m unittest tests/test_card_agent.py
```

### Docker
```bash
# Build and run with Docker
docker-compose up --build
```

## Code Style

Follow the guidelines in `CODING_STYLE.md`:
- Snake case for files and variables (`snake_case`)
- Pascal case for classes (`PascalCase`)
- Google Python style docstrings
- Use Black for code formatting and Ruff for linting

## Key Patterns

1. **Agent Pattern**: All agents follow the `AgentInterface` and inherit from `BaseAgent`
2. **Tool Pattern**: Tools implement a `use()` method and are registered with agents
3. **ReAct Pattern**: Agents use Reasoning and Action cycles for complex tasks
4. **RAG Pattern**: Agents can retrieve relevant information from vector databases before generating responses

## Environment Setup

1. Set `GOOGLE_API_KEY` in your environment or .env file
2. Install dependencies from requirements.txt (currently empty, but would include langchain, chromadb, etc.)