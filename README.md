# AI Assistant - Enterprise-Grade Conversational AI System

A modular, production-ready AI assistant system with conversation management, multi-agent architecture, and distributed tracing.

## 🎯 Project Goals

Build a comprehensive AI assistant that includes:
- ✅ **Module 1**: Basic chatbot with OpenAI API (CURRENT)
- 📋 **Module 2**: Conversation history management
- 📋 **Module 3**: Session memory & persistence (Redis + PostgreSQL)
- 📋 **Module 4**: Function calling & tool use
- 📋 **Module 5**: Multi-agent system architecture
- 📋 **Module 6**: Distributed tracing (OpenTelemetry + Jaeger)
- 📋 **Module 7**: Multi-datacenter deployment (Kubernetes)

## 🚀 Module 1: Basic Chatbot

### Features
- Interactive CLI chatbot
- Streaming responses
- Conversation history tracking
- Token usage statistics
- Rich terminal UI

### Setup

1. **Create .env file:**
   ```bash
   cp .env.example .env
   ```

2. **Add your OpenAI API key to .env:**
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```

3. **Install dependencies:**
   ```bash
   source venv/bin/activate  # or `venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```

4. **Run the chatbot:**
   ```bash
   python main.py
   ```

### Commands

- Type your message to chat with the AI
- `/stats` - Show conversation statistics
- `/clear` - Clear conversation history
- `/help` - Show help
- `/quit` or `/exit` - Exit the chatbot

## 📁 Project Structure

```
ai-assistant/
├── src/
│   ├── core/              # Core functionality
│   │   ├── config.py      # Configuration management
│   │   └── client.py      # OpenAI client wrapper
│   ├── agents/            # Multi-agent system (Module 5)
│   ├── memory/            # Session & persistence (Module 3)
│   ├── tools/             # Function calling (Module 4)
│   └── tracing/           # Distributed tracing (Module 6)
├── tests/                 # Unit tests
├── config/                # Configuration files
├── docs/                  # Documentation
├── main.py                # Entry point
├── requirements.txt       # Python dependencies
└── .env.example           # Environment template
```

## 🔒 Security

**IMPORTANT:** Never commit your `.env` file or API keys to git!

The `.gitignore` is configured to exclude:
- `.env` and `.env.*` files
- `secrets/` directory
- `*.key` files

## 🎓 Learning Concepts

### Module 1 Covers:
- OpenAI API basics
- Prompt engineering
- Token management
- Streaming responses
- Error handling
- Configuration management with Pydantic
- Rich CLI interfaces

### What You'll Learn:
1. **API Integration** - How to call external AI APIs
2. **Configuration Management** - Environment variables and validation
3. **Error Handling** - Graceful failure and retry logic
4. **User Experience** - Building interactive CLI tools
5. **Code Organization** - Modular, maintainable architecture

## 📚 Next Modules

### Module 2: Conversation Management
- Context window optimization
- Message history pruning
- Token counting with tiktoken
- Conversation summarization

### Module 3: Memory & Persistence
- Redis for short-term session memory
- PostgreSQL for long-term storage
- User context tracking
- Conversation retrieval

### Module 4: Function Calling
- Tool definition with JSON schemas
- Dynamic function execution
- Tool chaining and workflows
- Error recovery strategies

### Module 5: Multi-Agent System
- Agent orchestration
- Task delegation
- Specialized worker agents
- Inter-agent communication

### Module 6: Distributed Tracing
- OpenTelemetry instrumentation
- Trace context propagation
- End-to-end utterance tracking
- Jaeger visualization

### Module 7: Production Deployment
- Docker containerization
- Kubernetes orchestration
- Multi-region deployment
- Load balancing and failover

## 🛠️ Tech Stack

- **Language**: Python 3.12+
- **AI API**: OpenAI GPT-4
- **CLI**: Rich, Prompt Toolkit
- **Config**: Pydantic, python-dotenv
- **Testing**: pytest
- **Tracing**: OpenTelemetry (coming in Module 6)
- **Orchestration**: Kubernetes (coming in Module 7)

## 📝 License

Free to use for learning purposes.

---

**Current Progress:** Module 1 - Basic Chatbot ✅

Built as a learning project with [Claude Code](https://claude.com/claude-code)
