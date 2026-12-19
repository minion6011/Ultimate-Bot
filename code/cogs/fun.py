import discord
from discord import app_commands
from discord.ext import commands

import random

class Fun(commands.Cog,
        name="Fun",
        description = "Commands used for recreational purposes",
        group_extras = {
            "emoji": "🎉",
            "color": discord.Color.purple()
        }
    ):
    def __init__(self, client: commands.Bot) -> None:
        self.client = client

    
    @app_commands.command(
        name="num_extractor",
        description="Extract a random number, default: 0-10",
    )
    async def num_extractor(self, interaction: discord.Interaction, min: int = 0, max: int = 10):
        r = random.choice(range(min, max+1))
        embed = discord.Embed(
            title = f"Number `{r}` has been drawn",
            color = discord.Color.gold()
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


    @app_commands.command(
        name="casual",
        description="Extracts yes or no",
    )
    async def casual(self, interaction: discord.Interaction):
        ls = ["yes", "no"]
        r = random.choice(ls)
        embed = discord.Embed(
            title = r,
            color = discord.Color.blue()
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


    @app_commands.command(
        name="coinflip",
        description="Extracts heads or tails",
    )
    async def coinflip(self, interaction: discord.Interaction):
        coin = ['heads', 'tails']
        r = random.choice(coin)

        embed = discord.Embed(
            title = f"It came up {r} 🪙",
            color = discord.Color.gold()
        )
        embed.set_image(url='https://i.pinimg.com/originals/d7/49/06/d74906d39a1964e7d07555e7601b06ad.gif')
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Fun(client))