import discord
from discord.ext import commands

import random
from config import Config as config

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

    
    @commands.command(
        name="num_extractor",
        description="Extract a random number, default: 0-10",
        usage="[min] [max]"
    )
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def num_extractor(self, ctx, min: int = 0, max: int = 10):
        r = random.choice(range(min, max+1))
        embed = discord.Embed(
            title = f"Number `{r}` has been drawn",
            color = discord.Color.gold()
        )
        
        await ctx.send(embed=embed, delete_after=config.WDT)


    @commands.command(
        name="casual",
        description="Extracts yes or no",
    )
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def casual(self, ctx):
        ls = ["yes", "no"]
        r = random.choice(ls)
        embed = discord.Embed(
            title = r,
            color = discord.Color.blue()
        )
        
        await ctx.send(embed=embed, delete_after=config.WDT)


    @commands.command(
        name="coinflip",
        description="Extracts heads or tails",
    )
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def coinflip(self, ctx):
        coin = ['heads', 'tails']
        r = random.choice(coin)

        embed = discord.Embed(
            title = f"It came up {r} 🪙",
            color = discord.Color.gold()
        )
        embed.set_image(url='https://i.pinimg.com/originals/d7/49/06/d74906d39a1964e7d07555e7601b06ad.gif')
        
        await ctx.send(embed=embed, delete_after=config.WDT)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Fun(client))