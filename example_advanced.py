"""
Advanced examples showing how to extend the agent with more sophisticated tools.
"""

from agent import OllamaAgent, Tool
import json
from datetime import datetime


def create_advanced_agent() -> OllamaAgent:
    """Create an agent with more advanced tools."""
    agent = OllamaAgent()
    
    # 1. File operations tool
    def read_file(filename: str) -> str:
        """Read contents of a file"""
        try:
            with open(filename, 'r') as f:
                return f.read()
        except FileNotFoundError:
            return f"File '{filename}' not found"
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    agent.register_tool(Tool(
        name="read_file",
        description="Reads the contents of a text file",
        func=read_file,
        parameters={"filename": "str: Path to the file"}
    ))
    
    # 2. JSON parsing tool
    def parse_json(json_string: str) -> str:
        """Parse and pretty-print JSON"""
        try:
            data = json.loads(json_string)
            return json.dumps(data, indent=2)
        except json.JSONDecodeError as e:
            return f"Invalid JSON: {str(e)}"
    
    agent.register_tool(Tool(
        name="parse_json",
        description="Parses and formats JSON data",
        func=parse_json,
        parameters={"json_string": "str: JSON string to parse"}
    ))
    
    # 3. Time/date tool
    def get_current_time() -> str:
        """Get current date and time"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    agent.register_tool(Tool(
        name="get_time",
        description="Returns the current date and time",
        func=get_current_time,
        parameters={}
    ))
    
    # 4. String analysis tool
    def analyze_text(text: str) -> str:
        """Analyze text statistics"""
        lines = text.split('\n')
        words = text.split()
        chars = len(text)
        
        return f"Lines: {len(lines)}, Words: {len(words)}, Characters: {chars}"
    
    agent.register_tool(Tool(
        name="analyze_text",
        description="Analyzes text and provides statistics",
        func=analyze_text,
        parameters={"text": "str: Text to analyze"}
    ))
    
    # 5. Data aggregation tool
    def aggregate_numbers(numbers_str: str) -> str:
        """Aggregate and analyze numbers"""
        try:
            numbers = [float(n.strip()) for n in numbers_str.split(',')]
            total = sum(numbers)
            avg = total / len(numbers)
            return f"Sum: {total}, Average: {avg}, Count: {len(numbers)}"
        except:
            return "Could not parse numbers. Provide comma-separated values."
    
    agent.register_tool(Tool(
        name="aggregate_numbers",
        description="Aggregates numbers and provides statistics",
        func=aggregate_numbers,
        parameters={"numbers_str": "str: Comma-separated numbers"}
    ))
    
    return agent


def main():
    """Run advanced examples."""
    agent = create_advanced_agent()
    
    # Example 1: Get current time
    print("\n" + "="*60)
    print("Example 1: Ask for current time")
    print("="*60)
    answer = agent.think_and_act("What is the current time? Tell me the time in a nice format.")
    print(f"\nFinal Answer:\n{answer}")
    
    # Example 2: Analyze numbers
    print("\n" + "="*60)
    print("Example 2: Analyze numbers")
    print("="*60)
    answer = agent.think_and_act("What is the average of these numbers: 10, 20, 30, 40, 50?")
    print(f"\nFinal Answer:\n{answer}")
    
    # Example 3: Multi-step reasoning
    print("\n" + "="*60)
    print("Example 3: Complex task")
    print("="*60)
    answer = agent.think_and_act(
        "Calculate: 5 times 12, then add 8. Then tell me if I multiply the result by 2, what do I get?"
    )
    print(f"\nFinal Answer:\n{answer}")


if __name__ == "__main__":
    main()
