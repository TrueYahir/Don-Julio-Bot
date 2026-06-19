import discord
from discord.ext import commands
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', case_insensitive=True, intents=discord.Intents.all())

@bot.event
async def on_ready():
    print(f'Bot online as {bot.user}')

async def main():
    async with bot:
        print("Iniciando")
        await bot.load_extension("music")
        print("Música cargada")
        await bot.start(os.getenv('DISCORD_TOKEN'))

if __name__ == "__main__":
    asyncio.run(main())