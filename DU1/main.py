import os
import json
import logging
from datetime import datetime
from pprint import pformat

import anthropic
from dotenv import dotenv_values

config = dotenv_values(".env")

client = anthropic.Anthropic(api_key=config.get("API_KEY"))
MODEL = config.get("MODEL")
MAX_TOKENS = int(config.get("MAX_TOKENS", 512))

logging.basicConfig(
    level=config.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# === Tool implementations ===
# Add your own functions here, then register them in TOOLS and AVAILABLE_FUNCTIONS below.

def get_current_time():
    return {"current_time": datetime.now().isoformat()}


TOOLS = [
    {
        "name": "get_current_time",
        "description": "Use this to get the current date and time.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
]

AVAILABLE_FUNCTIONS = {
    "get_current_time": get_current_time,
}


def execute_tool_call(tool_call):
    function_to_call = AVAILABLE_FUNCTIONS[tool_call.name]
    result = function_to_call(**tool_call.input)
    return {
        "type": "tool_result",
        "tool_use_id": tool_call.id,
        "content": json.dumps(result),
    }


def run_conversation(messages, system="You are a helpful AI assistant."):
    round=1
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=system,
            messages=messages,
            tools=TOOLS,
        )
        logger.info("--- Round %d ---", round)
        round += 1
        logger.info("Response: %s", pformat(response.model_dump()))

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return response

        tool_calls = [block for block in response.content if block.type == "tool_use"]
        tool_results = [execute_tool_call(tool_call) for tool_call in tool_calls]

        messages.append({"role": "user", "content": tool_results})


def main():
    messages = [
        {"role": "user", "content": "What time is it right now?"},
    ]

    response = run_conversation(messages)

    logger.info("--- Full response: ---\n%s", pformat(response.model_dump()))
    print("\n\n\n--- Response text: ---")
    print(response.content[0].text)


if __name__ == "__main__":
    main()
