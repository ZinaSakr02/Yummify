import os
import re
import json
from dotenv import load_dotenv
from openai import OpenAI

from recipe_tools import find_recipes, recipe_tool_schema

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("Groq_API_KEY")
)

MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")

TOOLS = [recipe_tool_schema]


def clean_answer(text):
    # To remove <think>...</think> if the model returns its reasoning inside the text
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL)
    return text.strip()


def call_llm(messages):
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        temperature=0.2
    )
    return response.choices[0].message


def run_tool(call):
    try:
        arguments = json.loads(call.function.arguments or "{}")
        if call.function.name == "find_recipes":
            return find_recipes(**arguments)
        return {"error": "unknown tool"}
    except Exception as error:
        return {"error": str(error)}


def get_response(messages):
    # work on a copy: tool calls stay inside this function,
    # app.py only keeps the final answer in the chat history
    messages = list(messages)

    message = call_llm(messages)

    # the model may call the tool (at most 3 rounds)
    for _ in range(3):
        if not message.tool_calls:
            break

        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in message.tool_calls
            ]
        })

        for call in message.tool_calls:
            result = run_tool(call)
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, ensure_ascii=False)
            })

        message = call_llm(messages)

    answer = clean_answer(message.content)
    return answer or "Sorry, I could not get an answer. Please try again."