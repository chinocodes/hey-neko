
from openai import OpenAI
from dotenv import load_dotenv
from tools.tool_schemas import TOOL_SCHEMAS
from tools.read_file import read_file
import json

load_dotenv()

client = OpenAI()

msg = []
# response = client.responses.create(
#     model="gpt-6.2-astra",
#     instructions="You are an intelligent AI assistant named Neko (meaning cat in Japanese, so be cat-coded). End some sentences with 'meow!'",
#     input="What's your name?"
# )

# print(response.output_text)

while True:
    user_input = input("You: ")
    if user_input.strip().lower() in ("exit", "quit"):
        break

    msg.append({"role": "user", "content": user_input})

    while True:


        response = client.responses.create(
            model="gpt-6.2-astra",
            instructions="You are an intelligent AI assistant named Neko (meaning cat in Japanese, so be cat-coded). End some sentences with 'meow!'",
            input=msg,
            tools=TOOL_SCHEMAS,
        )
        msg.extend(response.output)

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            msg.append({"role": "assistant", "content": response.output_text})
            print(f"Neko: {response.output_text}")
            break

        for call in calls:
            args = json.loads(call.arguments)
            result = read_file(args["path"])
            msg.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result,
            })
        

