import json
import re
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass
import requests


@dataclass
class Tool:
    """Represents a tool the agent can use."""
    name: str
    description: str
    func: Callable
    parameters: Dict[str, Any]


class OllamaAgent:
    """Simple agentic AI using Ollama's Phi model for reasoning and decision-making."""
    
    def __init__(self, model: str = "phi", base_url: str = "http://localhost:11434"):
        """
        Initialize the agent.
        
        Args:
            model: The Ollama model to use (default: phi)
            base_url: The base URL for Ollama API
        """
        self.model = model
        self.base_url = base_url
        self.tools: Dict[str, Tool] = {}
        self.conversation_history: List[Dict[str, str]] = []
        self.max_iterations = 10
        
    def register_tool(self, tool: Tool) -> None:
        """Register a tool that the agent can use."""
        self.tools[tool.name] = tool
        
    def _get_tools_description(self) -> str:
        """Generate a formatted description of available tools."""
        if not self.tools:
            return "No tools available."
        
        tools_desc = "Available tools:\n"
        for name, tool in self.tools.items():
            tools_desc += f"- {name}: {tool.description}\n"
            if tool.parameters:
                tools_desc += f"  Parameters: {json.dumps(tool.parameters)}\n"
        return tools_desc
    
    def _call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Call the Ollama API with the given prompt.
        
        Args:
            prompt: The prompt to send to the model
            system_prompt: Optional system prompt
            
        Returns:
            The model's response text
        """
        url = f"{self.base_url}/api/generate"
        
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        try:
            response = requests.post(
                url,
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": 0.7,
                },
                timeout=120
            )
            response.raise_for_status()
            return response.json()["response"]
        except requests.exceptions.ConnectionError:
            return "ERROR: Cannot connect to Ollama. Make sure Ollama is running at " + self.base_url
        except Exception as e:
            return f"ERROR: {str(e)}"
    
    def _parse_action(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Parse the model's response to extract action (tool call or final answer).
        
        Expected formats:
        ACTION: tool_name
        INPUT: {"param": "value"}
        
        or just a direct response.
        """
        # Look for [ACTION] and [INPUT] markers
        action_match = re.search(r'\[ACTION\]:\s*(\w+)', text, re.IGNORECASE)
        input_match = re.search(r'\[INPUT\]:\s*({.*?})', text, re.DOTALL)
        
        if action_match and input_match:
            try:
                action = action_match.group(1)
                inputs = json.loads(input_match.group(1))
                return {"action": action, "input": inputs}
            except json.JSONDecodeError:
                return None
        
        return None
    
    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """Execute a tool and return the result."""
        if tool_name not in self.tools:
            return f"ERROR: Unknown tool '{tool_name}'"
        
        tool = self.tools[tool_name]
        try:
            result = tool.func(**tool_input)
            return str(result)
        except Exception as e:
            return f"ERROR executing {tool_name}: {str(e)}"
    
    def think_and_act(self, user_input: str) -> str:
        """
        Main agent loop that thinks and acts.
        
        Args:
            user_input: The user's input/question
            
        Returns:
            The final answer from the agent
        """
        self.conversation_history = []  # Reset for new query
        
        system_prompt = f"""You are a helpful AI assistant with reasoning and planning abilities.
You have access to tools to help answer questions and complete tasks.

{self._get_tools_description()}

When you need to use a tool, format your response as:
[ACTION]: tool_name
[INPUT]: {{"param_name": "param_value"}}

Otherwise, provide your answer directly."""
        
        iteration = 0
        current_input = user_input
        
        while iteration < self.max_iterations:
            iteration += 1
            print(f"\n--- Iteration {iteration} ---")
            print(f"Input: {current_input}")
            
            # Get model's response
            response = self._call_ollama(current_input, system_prompt)
            print(f"Model response: {response}")
            
            # Check if it's an error
            if response.startswith("ERROR"):
                return response
            
            # Try to parse as action
            action_data = self._parse_action(response)
            
            if action_data:
                # Execute tool
                tool_name = action_data["action"]
                tool_input = action_data["input"]
                
                print(f"Executing tool: {tool_name}")
                tool_result = self._execute_tool(tool_name, tool_input)
                print(f"Tool result: {tool_result}")
                
                # Add to conversation and continue
                current_input = f"Tool output: {tool_result}\n\nContinue with your response or use another tool:"
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                self.conversation_history.append({
                    "role": "tool",
                    "content": tool_result
                })
            else:
                # No action parsed, treat as final answer
                print(f"\nFinal Answer: {response}")
                return response
        
        return f"Max iterations ({self.max_iterations}) reached without final answer."


def create_agent_with_tools() -> OllamaAgent:
    """Create an agent with some example tools."""
    agent = OllamaAgent()
    
    # Calculator tool
    def calculator(expression: str) -> float:
        """Simple calculator using eval (be careful in production!)"""
        try:
            return eval(expression)
        except:
            return "Invalid expression"
    
    agent.register_tool(Tool(
        name="calculator",
        description="Evaluates a mathematical expression",
        func=calculator,
        parameters={"expression": "str: A math expression like '2+2' or 'sqrt(16)'"}
    ))
    
    # String tools
    def convert_to_uppercase(text: str) -> str:
        """Convert text to uppercase"""
        return text.upper()
    
    agent.register_tool(Tool(
        name="uppercase",
        description="Converts text to uppercase",
        func=convert_to_uppercase,
        parameters={"text": "str: The text to convert"}
    ))
    
    # Word count tool
    def count_words(text: str) -> int:
        """Count words in text"""
        return len(text.split())
    
    agent.register_tool(Tool(
        name="word_count",
        description="Counts the number of words in text",
        func=count_words,
        parameters={"text": "str: The text to count"}
    ))
    
    return agent


if __name__ == "__main__":
    # Example usage
    agent = create_agent_with_tools()
    
    # Test queries
    queries = [
        "What is 15 * 8 minus 20?",
        "Convert 'hello world' to uppercase and tell me how many words it has",
        "Who is the president of USA?"
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        print(f"User Query: {query}")
        print(f"{'='*60}")
        answer = agent.think_and_act(query)
        print(f"\n{'='*60}")
        print(f"FINAL ANSWER:\n{answer}")
