# Simple Agentic AI with Ollama Phi

A lightweight agentic AI framework that uses Ollama's Phi model for reasoning and decision-making with tool calling capabilities.

## Features

- **Local Model Execution**: Uses Ollama to run Phi model locally (no API keys needed)
- **Tool Calling**: Agent can use registered tools to solve problems
- **Reasoning Loop**: Think-and-act loop for complex problem solving
- **Extensible**: Easy to add custom tools

## Prerequisites

1. **Ollama installed and running**
   - Download from https://ollama.ai
   - Pull the Phi model: `ollama pull phi`
   - Start Ollama: `ollama serve` (it runs on http://localhost:11434 by default)

2. **Python 3.8+**

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Agent Setup

```python
from agent import create_agent_with_tools

# Create agent with example tools
agent = create_agent_with_tools()

# Ask the agent something
response = agent.think_and_act("What is 25 * 4 minus 10?")
print(response)
```

### Custom Tools

```python
from agent import OllamaAgent, Tool

agent = OllamaAgent()

# Register a custom tool
def my_tool(param1: str) -> str:
    return f"Processed: {param1}"

agent.register_tool(Tool(
    name="my_tool",
    description="Does something with text",
    func=my_tool,
    parameters={"param1": "str: Input parameter"}
))

# Use it
result = agent.think_and_act("Use my_tool with 'hello'")
```

## How It Works

1. **Initialization**: Agent loads the Phi model via Ollama
2. **Tool Registration**: You register tools the agent can call
3. **Reasoning**: When given a task:
   - Agent analyzes the task
   - Decides which tools to use (if any)
   - Calls tools with appropriate parameters
   - Interprets results and continues or provides final answer
4. **Response**: Returns the final answer

## Tool Response Format

The agent expects tool invocations in this format:

```
[ACTION]: tool_name
[INPUT]: {"param1": "value1", "param2": "value2"}
```

## Example Tools Included

- **calculator**: Evaluates mathematical expressions
- **uppercase**: Converts text to uppercase
- **word_count**: Counts words in text

## Configuration

Edit the `OllamaAgent` initialization:

```python
agent = OllamaAgent(
    model="phi",  # Change model if using different one
    base_url="http://localhost:11434"  # Ollama URL
)
```

## Running the Examples

```bash
python agent.py
```

This will run the agent on some example queries.

## Troubleshooting

- **ConnectionError**: Make sure Ollama is running (`ollama serve`)
- **Model not found**: Pull the model with `ollama pull phi`
- **Slow responses**: Phi is fast but depends on your hardware. For faster responses on CPU, ensure you have good system resources

## Next Steps

- Add more tools (web search, file operations, database queries, etc.)
- Implement memory/context for multi-turn conversations
- Add streaming responses
- Create specialized agents for specific domains
- Integrate with other APIs
