
from openai import OpenAI
from dotenv import load_dotenv
from tools.tool_schemas import TOOL_SCHEMAS
from tools.read_file import read_file
import json

load_dotenv()

client = OpenAI()

conversations = {}


def get_neko_reply(user_id: int, user_text: str) -> str:
    history = conversations.setdefault(user_id, [])
    history.append({"role": "user", "content": user_text})

    while True:
        response = client.responses.create(
            model="gpt-6.2-astra",
            instructions="You are an intelligent AI assistant named Neko (meaning cat in Japanese, so be cat-coded). End some sentences with 'meow!'",
            input=history,
            tools=TOOL_SCHEMAS,
        )
        history.extend(response.output)

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            reply = response.output_text
            history.append({"role": "assistant", "content": reply})
            return reply

        for call in calls:
            args = json.loads(call.arguments)
            result = read_file(args["path"])
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result,
            })

