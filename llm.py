
from openai import OpenAI
from dotenv import load_dotenv
from tools.tool_schemas import TOOL_SCHEMAS
from tools.registry import TOOL_REGISTRY
import json
import asyncio
import os
import discord
from helpers.response_item_dict import _response_item_dict
from helpers.save_conversation_items import save_conversation_items
from helpers.load_conversation import load_conversation

load_dotenv()

client = OpenAI()




def get_neko_reply(user_id: int, user_text: str) -> str:
    conversation_id, history = load_conversation(user_id)
    history.append({"role": "user", "content": user_text})
    save_conversation_items(conversation_id, history, len(history) - 1)

    while True:
        response = client.responses.create(
            model="gpt-6.2-astra",
            instructions="You are an intelligent AI assistant named Neko (meaning cat in Japanese, so be cat-coded). End some sentences with 'meow!'",
            input=_remove_unanswered_function_calls(history),
            tools=TOOL_SCHEMAS,
        )
        response_items = [_response_item_dict(item) for item in response.output]
        response_start = len(history)
        history.extend(response_items)
        save_conversation_items(conversation_id, history, response_start)

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        for call in calls:
            args = json.loads(call.arguments)
            tool = TOOL_REGISTRY.get(call.name)
            if not tool:
                result = f"Unknown tool: {call.name}"
            else:
                try:
                    result = tool(**args)
                except Exception as exc:
                    result = f"Tool {call.name} failed: {exc}"
            if result is None:
                result = f"{call.name} completed without a return value."
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": str(result),
            })
            save_conversation_items(conversation_id, history, len(history) - 1)


def _remove_unanswered_function_calls(items: list[dict]) -> list[dict]:
    """Drop stale function calls whose output was never saved."""
    output_ids = {
        item.get("call_id")
        for item in items
        if item.get("type") == "function_call_output"
    }
    unanswered_ids = {
        item.get("call_id")
        for item in items
        if item.get("type") == "function_call" and item.get("call_id") not in output_ids
    }
    return [
        item for item in items
        if not (item.get("type") == "function_call" and item.get("call_id") in unanswered_ids)
    ]


intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    print(f"Neko is online, meow!")

@bot.event
async def on_message(message):
    # preventing neko from replying to bots
    if message.author.bot:
        return
    # only respond to me
    if message.author.id != int(os.getenv("DISCORD_USER_ID", "0")):
        return
    
    reply = await asyncio.to_thread(
        get_neko_reply,
        message.author.id,
        message.content,
    )
    await message.reply(reply)


bot.run(os.environ["DISCORD_BOT_TOKEN"])

    
