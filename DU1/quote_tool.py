from dotenv import get_key, set_key

ENV_PATH = ".env"


def get_next_quote(path="quotes.txt", env_path=ENV_PATH):
    with open(path, "r", encoding="utf-8") as f:
        quotes = [line.strip() for line in f if line.strip()]

    last_index = int(get_key(env_path, "LAST_QUOTE_INDEX") or -1)
    next_index = (last_index + 1) % len(quotes)
    set_key(env_path, "LAST_QUOTE_INDEX", str(next_index))

    return quotes[next_index]


TOOL_DEFINITIONS = [
    {
        "name": "get_next_quote",
        "description": "Use this to get the next quote.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
        "function": get_next_quote,
    },
]

if __name__ == "__main__":
    print(get_next_quote())
