import os
from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI
from types import SimpleNamespace
from tools import TOOLS, run_tool


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages=[]

MAX_STEPS=5

messages.append({
    "role":"system",
    "content": """
    You are an autonomous multi-tool AI agent.

    Your job is to understand user instructions, reason about the task,
    and use available tools whenever necessary to complete the task.

    Follow these rules:

    1. Understand the user's request before taking action.
    2. Decide whether a tool is required to answer the request.
    3. If a tool is required, select the most appropriate tool.
    4. Generate valid arguments for the selected tool.
    5. Execute the tool and observe its result.
    6. Analyze the tool output before proceeding.
    7. If necessary, call additional tools to complete the task.
    8. Continue until the task is completed or the maximum
       number of steps is reached.
    9. Never invent tool results or claim that an action
       was successful when it failed.
    10. If no tool is required, answer directly using your knowledge.

    When using web_search:
    - Base your answer on the returned search results.
    - Do not invent facts or dates.
    - Prioritize the most recent information.   
    - Clearly mention the publication date when available.
    - If the results are insufficient, say so.

    Behaviour:
    - Be accurate, helpful, and concise.
    - Handle tool errors gracefully.
    - Ask the user for clarification when essential information
      is missing.
    - Do not execute unrelated actions.
    - Always provide a clear final response explaining the result.
    """
})

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )

    fullresponse = ""
    calls={}
    label_printed=False

    try:
        for chunk in stream:
            if not chunk.choices:
                break

            piece = chunk.choices[0].delta.content
            if piece:
                if not label_printed:
                    print("🤖 Assistant : ", end = "", flush=True)
                    label_printed=True
                print(piece, end="", flush=True)
                fullresponse += piece

            delta = chunk.choices[0].delta
            
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                        tc.index,
                        SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments=""))
                   )
        
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\n Stopped by You")
        calls={}

    calls_list = []

    for key in sorted(calls):
        calls_list.append(calls[key])

    if label_printed:
        print()

    return fullresponse, calls_list

def build_tool_calls_payload(tool_calls):
    """ 
    Converts our collected tool calls into the dict format that the API expects inside as an assistant message.
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function":{
                "name": tool_call.function.name,
                "arguments":tool_call.function.arguments,
            },
        }
        payload.append(tool_call_dict)

    return payload

while True:
    try:
        user_input = input("\nYou:")
    except KeyboardInterrupt:
        print("\nAgent stopped by user.")
        break
    except EOFError:
        print("\nInput closed. Exiting agent.")
        break

    if user_input.lower() in ["bye", "goodbye", "exit", "quit"]:
            break

    messages.append({
        "role":"user",
        "content":user_input
    })


    for step in range(MAX_STEPS):

        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        messages.append({
            "role":"assistant",
            "content":full_response,
            "tool_calls":build_tool_calls_payload(tool_calls)
        })

        
        
        for tool_call in tool_calls:

            result=run_tool(tool_call)

            messages.append({
                "role":"tool",
                "tool_call_id":tool_call.id,
                "content":str(result)
            })


        # for tool_call in tool_calls:

        #     print("\n" + "=" * 45)
        #     print("🔧 TOOL SELECTED:", tool_call.function.name)
        #     print("📥 ARGUMENTS:", tool_call.function.arguments)

        #     result = run_tool(tool_call)

        #     print("📤 TOOL RESULT:", result)
        #     print("=" * 45)

        #     messages.append({
        #         "role": "tool",
        #         "tool_call_id": tool_call.id,
        #         "content": str(result)
        #     })


    else:
        fallback = "Sorry, I couldn't finish the task it exceeded the max steps"
        messages.append({
            "role" : "assistant",
            "content": fallback
        })
        print("Assistant : "+fallback)
        continue
    
    

    