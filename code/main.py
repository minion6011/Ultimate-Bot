# main.py
from discord.ext import commands
import discord

from config import Config as config

EXTENSIONS = config.EXTENSIONS




INTENTS = discord.Intents.default()
INTENTS.message_content = True

client = commands.Bot(
    intents=INTENTS,
    command_prefix="-?"
)

@client.command()
async def sync(ctx):
    fmt = await client.tree.sync()
    await ctx.send(f"Synced {len(fmt)} commands.")

@client.event
async def setup_hook():
    for extension in EXTENSIONS:
        try:
            await client.load_extension(extension)
            print(f'{extension} extension loaded.')
        except Exception as e:
            print(f'Failed to load {extension} extension: {e}')




client.run(config.token)