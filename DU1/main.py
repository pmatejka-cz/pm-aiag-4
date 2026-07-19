import os
import json
import logging
from pprint import pformat
from pyexpat.errors import messages

import anthropic
from dotenv import dotenv_values

from gettime_tool import TOOL_DEFINITIONS as GETTIME_TOOL_DEFINITIONS
from quote_tool import TOOL_DEFINITIONS as QUOTE_TOOL_DEFINITIONS

TOOL_DEFINITIONS = GETTIME_TOOL_DEFINITIONS + QUOTE_TOOL_DEFINITIONS

config = dotenv_values(".env")

client = anthropic.Anthropic(api_key=config.get("API_KEY"))
MODEL = config.get("MODEL")
MAX_TOKENS = int(config.get("MAX_TOKENS", 512))

logging.basicConfig(
    level=config.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

TOOLS = [
    {k: v for k, v in tool.items() if k != "function"}
    for tool in TOOL_DEFINITIONS
]

AVAILABLE_FUNCTIONS = {
    tool["name"]: tool["function"] for tool in TOOL_DEFINITIONS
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
        logger.debug("--- Round %d ---", round)
        round += 1
        logger.debug("Response: %s", pformat(response.model_dump()))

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

    # logger.info("--- Full response: ---\n%s", pformat(response.model_dump()))
    print("\n\n\n--- Response text: ---")
    print(response.content[0].text)

    messages = [
        {"role": "user", "content": "Get me a random quote and explain what it means."},
    ]

    response = run_conversation(messages)
    print("\n\n\n--- Response text: ---")
    print(response.content[0].text)


if __name__ == "__main__":
    main()
