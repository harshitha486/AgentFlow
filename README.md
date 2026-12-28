# AgentFlow 🤖

**An Autonomous Multi-Tool AI Agent built with Python and LLM-based Function Calling.**

AgentFlow is an AI-powered agent that understands natural-language instructions, dynamically selects appropriate tools, executes them, observes their results, and continues processing until the user's task is completed.

## 🚀 Features

- **Autonomous Tool Selection:** Dynamically chooses tools based on user instructions.
- **Multiple Tool Execution:** Supports multiple tool calls within a single execution cycle.
- **Streaming Responses:** Streams LLM responses in real time.
- **Web Search:** Retrieves current information using Tavily.
- **Weather Information:** Fetches weather information for different cities.
- **Calculator:** Performs mathematical calculations using Python AST parsing.
- **File Operations:** Reads and writes local text files.
- **Date & Time:** Retrieves the current date and time.
- **Execution Control:** Uses a maximum-step limit to prevent endless agent loops.
- **Conversation History:** Maintains context throughout the conversation.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| OpenAI SDK | LLM API integration |
| Groq / Compatible LLM API | Language model inference |
| Tavily API | Web search |
| Requests | Weather API integration |
| JSON | Tool arguments and communication |
| Python AST | Mathematical expression evaluation |
| python-dotenv | Environment configuration |

## 🏗️ Project Structure

```text
AgentFlow/
│
├── main.py          # Main agent execution loop
├── tools.py         # Tool definitions and execution
├── .env             # API keys and configuration
├── .gitignore       # Ignored files
└── README.md        # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/harshitha486/AgentFlow.git
cd AgentFlow
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install openai python-dotenv requests tavily-python
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

```env
BASE_URL=your_llm_api_base_url
API_KEY=your_llm_api_key
MODEL=your_model_name
TAVILY_API_KEY=your_tavily_api_key
```

Replace the placeholders with your actual API credentials.

### 5. Run the agent

```bash
python main.py
```

## 🔄 How It Works

AgentFlow follows an iterative agent execution workflow:

1. Receives a natural-language request from the user.
2. Sends the conversation history and available tool definitions to the LLM.
3. The LLM decides whether a tool is required.
4. If required, the LLM generates tool calls with JSON arguments.
5. The Python executor identifies and executes the requested functions.
6. Tool results are added to the conversation history.
7. The LLM processes the results and decides whether additional tools are needed.
8. Generates the final response when the task is completed.

## 🧰 Available Tools

| Tool | Description |
|---|---|
| `get_current_time` | Retrieves current date and time |
| `get_city_weather` | Retrieves weather information |
| `calculator` | Evaluates mathematical expressions |
| `web_search` | Searches the web using Tavily |
| `read_file` | Reads local text files |
| `write_file` | Creates or updates local text files |

## 💡 Example Interactions

**Example 1: Weather**

```text
You: What is the weather in Hyderabad?

Agent: [Calls weather tool]

Assistant: Current weather in Hyderabad: ...
```

**Example 2: Calculator**

```text
You: Calculate 25% of 840.

Agent: [Calls calculator tool]

Assistant: 25% of 840 is 210.
```

**Example 3: Multiple Tools**

```text
You: Tell me the weather in Hyderabad
and calculate 840 * 25%.

Agent: [Calls weather tool]
       [Calls calculator tool]

Assistant: Here are the results...
```


## 👩‍💻 Author

**Harshitha Medepally**

GitHub: [@harshitha486](https://github.com/harshitha486)

---

*Built to explore autonomous AI agents, LLM-based function calling, and multi-tool orchestration.*