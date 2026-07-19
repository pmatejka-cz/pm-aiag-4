from datetime import datetime


def get_current_time():
    return {"current_time": datetime.now().isoformat()}


TOOL_DEFINITIONS = [
    {
        "name": "get_current_time",
        "description": "Use this to get the current date and time.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
        "function": get_current_time,
    },
]
