
from openai import OpenAI
from dotenv import load_dotenv
from tools.tool_schemas import TOOL_SCHEMAS
from tools.read_file import read_file
import json
import asyncio
import os
import discord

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

    