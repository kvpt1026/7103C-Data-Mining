# Multi-Agent Code Generation System

A sophisticated multi-agent collaboration system that automatically generates complete code projects from natural language requirements. The system leverages LLM-powered agents working in concert to analyze requirements, design architecture, implement code, and evaluate quality.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      Orchestrator                           │
│         (Task Scheduling & Communication Management)        │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
                   ▼                               ▼                               ▼
┌───────────┐  ┌───────────┐  ┌───────────┐
│  Planning │  │  Coding   │  │ Evaluation│
│   Agent   │  │   Agent   │  │   Agent   │
└───────────┘  └───────────┘  └───────────┘
        │             │             │
        └─────────────┴─────────────┘
                      │
              ┌──────▼───────┐
              │   ToolKit     │
              │ (File I/O,    │
              │  Commands)    │
              └───────────────┘
```

## Agents

| Agent | Role | Responsibilities |
|-------|------|------------------|
| **Planning Agent** | Software Architect | Requirements analysis, architecture design, task decomposition |
| **Coding Agent** | Expert Programmer | Code implementation, file creation, best practices |
| **Evaluation Agent** | Code Reviewer | Quality assessment, bug detection, improvement suggestions |
| **Orchestrator** | Coordinator | Workflow management, inter-agent communication, state tracking |

## Features

- **Natural Language Input**: Describe your project in plain English
- **Automated Planning**: Intelligent task breakdown and architecture design
- **Multi-File Generation**: Creates complete project structures (HTML, CSS, JS, etc.)
- **Quality Evaluation**: Automated code review with scoring and suggestions
- **Communication Logging**: Full audit trail of agent interactions
- **Summary Reports**: Generated markdown reports for each project

## Installation

### Prerequisites

- Python 3.8+
- OpenAI-compatible API access (configured for SiliconFlow by default)

### Setup

```bash
# Clone or download the project
git clone <repository-url>
cd multi-agent-codegen

# Install dependencies
pip install openai

# (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### Configuration

Edit the configuration section in `multi_agent_codegen.py`:

```python
API_KEY = "your-api-key-here"
BASE_URL = "https://api.siliconflow.cn/v1/"  # Or your preferred API endpoint
MODEL = "deepseek-ai/DeepSeek-V3"            # Or your preferred model
OUTPUT_DIR = "./generated_project"           # Output directory
```

## Usage

### Interactive Mode

```bash
python multi_agent_codegen.py
```

Then follow the prompts:
- Enter your project requirements in natural language
- Type `demo` to run the built-in arXiv CS Daily example
- Type `quit` to exit

### Example Requirement

```
Build a todo list web application with:
1. Add, edit, and delete tasks
2. Mark tasks as complete
3. Filter by status (all, active, completed)
4. Local storage persistence
5. Clean, modern UI with animations
```

### Demo Mode

The system includes a built-in demo that generates an "arXiv CS Daily" website:

```bash
python multi_agent_codegen.py
# Enter: demo
```

## Workflow

The system follows a three-phase pipeline:

### Phase 1: Planning
1. Planning Agent analyzes user requirements
2. Generates project architecture
3. Creates task breakdown with file assignments

### Phase 2: Implementation
1. Coding Agent receives tasks sequentially
2. Generates complete, working code for each file
3. Files are created in the output directory

### Phase 3: Evaluation
1. Evaluation Agent reviews all generated code
2. Provides quality score (1-10)
3. Identifies issues and suggests improvements

## Output Structure

```
generated_project/
├── index.html          # Main entry point
├── css/
│   └── styles.css      # Styling
├── js/
│   └── app.js          # Application logic
└── REPORT.md           # Generation summary report
```

## ToolKit API

The `ToolKit` class provides agents with file system and command capabilities:

| Method | Description |
|--------|-------------|
| `create_file(filename, content)` | Create a new file |
| `read_file(filename)` | Read file contents |
| `list_files()` | List all project files |
| `execute_command(command)` | Execute shell command (restricted) |

### Security

Command execution is restricted to safe operations:
- `python` - Python scripts
- `node` - Node.js scripts
- `cat` - File viewing
- `ls` - Directory listing
- `echo` - Output text

## Customization

### Adding New Agents

Extend the `BaseAgent` class:

```python
class CustomAgent(BaseAgent):
    def __init__(self, toolkit: ToolKit):
        super().__init__("Custom Agent", "specialist role", toolkit)
    
    def get_system_prompt(self) -> str:
        return """Your custom system prompt here..."""
    
    def custom_method(self, params):
        # Your implementation
        pass
```

### Modifying Prompts

Each agent's behavior can be customized by overriding `get_system_prompt()` in the respective agent class.

## Report Format

Generated `REPORT.md` includes:
- Project overview (name, description)
- List of created files
- Completed tasks count
- Evaluation score and pass/fail status
- Issues found and suggestions
- Communication log (last 10 entries)

## Limitations

- Relies on LLM API availability and quality
- Complex projects may require manual refinement
- JSON parsing may fail with non-compliant LLM responses
- Command execution timeout: 30 seconds

## Troubleshooting

### JSON Parse Errors
The system includes fallback handling for malformed JSON responses. If you see "JSON parse failed" warnings, the system will use default structures.

### API Errors
Check your API key and endpoint configuration. Ensure your API provider supports the specified model.

### File Creation Issues
Ensure the output directory is writable and has sufficient disk space.

## License

MIT License - See LICENSE file for details.

## Contributing

Contributions welcome! Please submit pull requests with:
- Clear description of changes
- Updated documentation if applicable
- Test coverage for new features

## Acknowledgments

- Built with OpenAI-compatible API
- Inspired by multi-agent system research
- Default model: DeepSeek-V3 via SiliconFlow
