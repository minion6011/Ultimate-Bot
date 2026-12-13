import discord
from discord import app_commands
from discord.ext import commands

import datetime

from config import Config as config

class Moderation(commands.Cog,
        name = "Moderation",
        description = "Commands used for moderating the server or its members",
        group_extras = {
            "emoji": "🛡️",
            "color": discord.Color.dark_blue()
        }
    ):
    def __init__(self, client: commands.Bot) -> None:
        self.client = client

    async def cog_load(self) -> None:
        self.ban_ctx = app_commands.ContextMenu(
            name='Ban User',
            callback=self.ban_ctxm,
        )
        self.client.tree.add_command(self.ban_ctx)
    
    async def cog_unload(self) -> None:
        self.client.tree.remove_command(self.ban_ctx.name, type=self.ban_ctx.type)
    
    @app_commands.checks.has_permissions(ban_members=True)
    @app_commands.guild_only()
    async def ban_ctxm(self, interaction: discord.Interaction, message: discord.Message):
        if not interaction.guild:
            raise app_commands.errors.NoPrivateMessage()

        await interaction.guild.ban(message.author)
    
        embed = discord.Embed(title="The user has been banned!", color=discord.Color.red())
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


    @commands.command(
        name="nuke",
        description="Delete messages in the chat where it is used",
        usage="<amount>"
    )
    @commands.guild_only()
    @commands.has_permissions(manage_messages=True)
    @commands.cooldown(1, 20, commands.BucketType.user)
    async def nuke(self, ctx, amount: int = 50):
        max = config.Moderation.MaxNukeAmount

        if amount > 0 and amount < max:
            await ctx.channel.purge(limit=amount)

            embed = discord.Embed(
                title = f"{amount} messages deleted",
                color = discord.Color.red()
            )
            embed.set_image(url="https://www.19fortyfive.com/wp-content/uploads/2021/10/Nuclear-Weapons-Test.jpg")
            
            await ctx.send(embed=embed, delete_after=config.WDT)
        else:
            embed = discord.Embed(
                title = f"Unable to delete messages, the supported range is `0-{max}`",
                color=discord.Color.red()
            )

            await ctx.send(embed=embed, delete_after=config.EDT)


    @commands.command(
        name="kick",
        description="Kick a member from the server",
        usage="<@member> [reason]"
    )
    @commands.guild_only()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member : discord.Member, *, reason = None):
        if member == None:
            embed = discord.Embed(
                title = "Please enter a valid member",
                color = discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=config.EDT)
            return
        
        await member.kick(reason=reason)

        embed = discord.Embed(
            title = "The member was kicked",
            color = discord.Color.red()
        )
        if (reason != None):
            embed.description=f"**Reason:** `{reason}`"

        await ctx.send(embed=embed, delete_after=config.WDT)

    
    @commands.command(
        name="ban",
        description="Ban a member from the server",
        usage="<@member> [reason]"
    )
    @commands.guild_only()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member : discord.Member, *, reason = None):
        if member == None:
            embed = discord.Embed(
                title = "Please enter a valid member",
                color = discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=config.EDT)
            return

        await member.ban(reason=reason)
        
        embed = discord.Embed(title="Member was banned", color=discord.Color.red())
                
        await ctx.send(embed=embed, delete_after=config.WDT)


    @commands.command(
        name="unban",
        description="Unban a member from the server",
        usage="<userid>"
    )
    @commands.guild_only()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, user: discord.User):
        if user == None:
            embed = discord.Embed(
                title = "Please enter a valid user",
                color = discord.Color.red()
            )

            await ctx.send(embed=embed, delete_after=config.EDT)
        else:
            await ctx.guild.unban(user)

            embed = discord.Embed(
                title = f"`{user.name}` has been unbanned",
                color = discord.Color.red()
            )
            
            await ctx.send(embed=embed, delete_after=config.WDT)
    

    @commands.command(
        name="slowmode",
        description="Set the slowmode of the channel",
        usage="<seconds>"
    )
    @commands.guild_only()
    @commands.has_permissions(manage_channels=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def slowmode(self, ctx, seconds: int):
        await ctx.channel.edit(slowmode_delay=seconds)

        embed = discord.Embed(
            title = "Slowmode",
            description = f"A slowmode of `{seconds}`s was set for this channel",
            colour=discord.Colour.yellow()
        )
        await ctx.send(embed=embed, delete_after=config.WDT)


    @app_commands.command(
        name='timeout',
        description='Timeouts a user for a specific time'
    )
    @app_commands.checks.has_permissions(moderate_members=True)
    @app_commands.guild_only()
    async def timeout(self, interaction: discord.Interaction, member: discord.Member, seconds: int = 0, minutes: int = 0, hours: int = 0, days: int = 0, reason: str | None = None):
        duration = datetime.timedelta(seconds=seconds, minutes=minutes, hours= hours, days=days)
        await member.timeout(duration, reason=reason)

        embed = discord.Embed(
            title="Timeout",
            description=f"{member.mention} was timeouted until for {duration}",
            colour=discord.Colour.red()
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Moderation(client))