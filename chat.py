import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from openai import OpenAI


BASE_URL = "http://localhost:1234/v1"
MODEL = "gemma-4-e4b-uncensored-hauhaucs-aggressive"
TIMEZONE = "America/New_York"
SYSTEM_PROMPT = (
    "You are a helpful assistant. When you need to know the current date or time, "
    "use the get_current_datetime tool."
)

client = OpenAI(base_url=BASE_URL, api_key="lm-studio")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": (
                "Returns the current local date, time, day of the week, and timezone. "
                "Call this whenever the user asks about the current date, time, day, or anything time-sensitive."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "enum": ["full", "date_only", "time_only"],
                        "description": (
                            "'full' returns date + time + timezone (default), "
                            "'date_only' returns just the date, "
                            "'time_only' returns just the time."
                        ),
                    }
                },
                "required": [],
            },
        },
    }
]


def get_current_datetime(format: str = "full") -> str:
    tz = ZoneInfo(TIMEZONE)
    now = datetime.now(tz)
    if format == "date_only":
        return now.strftime("%A, %B %d, %Y")
    if format == "time_only":
        return now.strftime("%I:%M:%S %p %Z")
    return now.strftime("%A, %B %d, %Y at %I:%M:%S %p %Z")


TOOL_HANDLERS = {
    "get_current_datetime": lambda args: get_current_datetime(args.get("format", "full")),
}


def handle_tool_calls(tool_calls: list) -> list[dict]:
    results = []
    for call in tool_calls:
        name = call.function.name
        args = json.loads(call.function.arguments or "{}")
        handler = TOOL_HANDLERS.get(name)
        result = handler(args) if handler else f"Unknown tool: {name}"
        print(f"  [tool] {name}({args}) → {result}")
        results.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": result,
        })
    return results


def chat(messages: list[dict]) -> str:
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        choice = response.choices[0]

        if choice.finish_reason == "tool_calls":
            assistant_msg = choice.message
            messages.append(assistant_msg)
            tool_results = handle_tool_calls(assistant_msg.tool_calls)
            messages.extend(tool_results)
            continue

        return choice.message.content


def main():
    print(f"LM Studio Date-Time Chat")
    print(f"  Model   : {MODEL}")
    print(f"  API     : {BASE_URL}")
    print(f"  Timezone: {TIMEZONE}")
    print("Type 'exit' or 'quit' to stop.\n")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})
        reply = chat(messages)
        messages.append({"role": "assistant", "content": reply})
        print(f"\nAssistant: {reply}\n")


if __name__ == "__main__":
    main()
