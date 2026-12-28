import os
import json
import ast
import math
import operator
import requests

from datetime import datetime
from tavily import TavilyClient


tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)



def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text


def calculator(expression: str):
    # Only allow these mathematical operators
    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    # Only allow these mathematical functions
    allowed_functions = {
        "sqrt": math.sqrt,
        "pow": pow,
        "abs": abs,
        "round": round,
    }

    def evaluate(node):

        # Numbers
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numeric values are allowed")
            return node.value

        # Binary operations: +, -, *, /, etc.
        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type is ast.Pow and abs(right) > 1000:
                raise ValueError("Exponent too large")

            result = allowed_operators[op_type](left, right)

            if isinstance(result, (int, float)):
                if not math.isfinite(result):
                    raise ValueError("Result is too large")
            
            return result

        # Unary operations: -5, +5
        elif isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Unary operator not allowed")

            return allowed_operators[op_type](evaluate(node.operand))

        # Function calls: sqrt(144), abs(-5)
        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            func_name = node.func.id

            if func_name not in allowed_functions:
                raise ValueError("Function not allowed")

            if node.keywords:
                raise ValueError("Keyword arguments are not allowed")

            args = [evaluate(arg) for arg in node.args]

            return allowed_functions[func_name](*args)

        else:
            raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)
        return str(result)

    except Exception as e:
        return f"Calculation error: {e}"

def web_search(query: str):
    try:
        response = tavily.search(
            query=query,
            search_depth="advanced",
            topic="general",
            max_results=5
        )

        results = []

        for item in response["results"]:
            results.append({
                "title": item["title"],
                "url": item["url"],
                "content": item["content"]
            })

        return results

    except Exception as e:
        return {
            "error": str(e)
        }

def read_file(filename):
    """
    Reads the contents of a local text file.
    """
    try:
        with open(filename, "r", encoding="utf-8") as file:
            content = file.read()

        return content

    except FileNotFoundError:
        return f"Error: File '{filename}' not found."

    except Exception as e:
        return f"Error reading file: {str(e)}"


def write_file(filename, content):
    """
    Writes content into a local text file.
    """
    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(content)

        return f"Successfully created/updated '{filename}'."

    except Exception as e:
        return f"Error writing file: {str(e)}"

def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}

    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e:
        result = f"Error while running {func_name} : {e}"
    
    return str(result)


TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Returns the exact time and the date",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City to get the weather for"
                    }
                },
                "required": ["city"]
            }
        }
    },
        {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to calculate"
                    }
                },
                "required": ["expression"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "read_file",
         "description": "Read the contents of a local text file.",
         "parameters": {
              "type": "object",
              "properties": {
                    "filename": {
                      "type": "string",
                       "description": "The name or path of the text file to read."
                   }
                },
                "required": ["filename"]
            }
        }
    },

    {
        "type": "function",
         "function": {
            "name": "web_search",
            "description": "Search the web for current information.",
            "parameters": {
            "type": "object",
             "properties": {
                  "query": {
                       "type": "string",
                      "description": "The search query."
                 }
              },
              "required": ["query"]
            }
        }
    },

    {
     "type": "function",
     "function": {
            "name": "write_file",
            "description": "Create or write content into a local text file.",
            "parameters": {
             "type": "object",
        "properties": {
                  "filename": {
                        "type": "string",
                       "description": "Name of the file to create or update."
                    },
                    "content": {
                     "type": "string",
                     "description": "Text content to write into the file."
                    }
                },
                "required": ["filename", "content"]
            }
        }
    }

]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "calculator": calculator,
    "web_search": web_search,
    "read_file": read_file,
    "write_file": write_file
}