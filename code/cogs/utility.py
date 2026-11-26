import discord
from discord import app_commands
from discord.ext import commands

import datetime, psutil, requests

from config import Config as config

class Utility(commands.Cog, name="Utility"):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client

	@commands.command(
		name="infobot",
		description="Send the bot stats (cpu, memory, ping)"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def infobot(self, ctx):
		time_boot = datetime.datetime.fromtimestamp(
			psutil.boot_time()
		).strftime("`%Y-%m-%d %H:%M:%S`")

		embed = discord.Embed(
			title = 'System Resource Usage',
			description = 'See CPU and memory usage of the system.',
			color = discord.Color.blue()
		)
		embed.add_field(
			name = '`💻` **CPU Usage**', 
			value = f'{psutil.cpu_percent()}%', 
			inline = False
		)
		embed.add_field(
			name = '`💾` **Memory Usage**',
			value = f'{psutil.virtual_memory().percent}%',
			inline = True
		)
		embed.add_field(
			name = '`💾` **Available Memory**',
			value = f'{round(psutil.virtual_memory().available * 100 / psutil.virtual_memory().total, 1)}%',
			inline = True
		)
		embed.add_field(
			name = '`🌐` **Ping**',
			value = f'{round(self.client.latency * 1000)}ms',
			inline = False
		)
		embed.add_field(
			name = '`🕰️` **Last Boot**',
			value = time_boot
		)

		await ctx.send(embed=embed)


	@commands.command(
		name="serverinfo",
		description="Send the Server info"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def serverinfo(self, ctx):
		embed = discord.Embed(
			title = f"`{ctx.guild.name}`",
			color = discord.Colour.blue()
		)
		if ctx.guild.description != None:
			embed.description = f"`{ctx.guild.description}`"
		
		embed.add_field(
			name = '`👑` Server owner',
			value = f"<@{ctx.guild.owner_id}>",
			inline = False
		)
		embed.add_field(
			name = '`👥` Members',
			value = f'`{ctx.guild.member_count}`', 
			inline = True
		)
		embed.add_field(
			name = '`📚` Roles',
			value = f'`{len(ctx.guild.roles)}`',
			inline = True
		)
		embed.add_field(
			name = f'`💬` Text channels',
			value = f'`{len(ctx.guild.text_channels)}`',
			inline = True
		)
		embed.add_field(
			name = f'`🔊` Voice channels', 
			value = f'`{len(ctx.guild.voice_channels)}`',
			inline = True
		)
		embed.add_field(
			name = f'`🗯️` Forums channels', 
			value = f"`{len(ctx.guild.forums)}`",
			inline = True
		)
		embed.add_field(
			name = '`📂`Number of Categories ',
			value = f'**`{len(ctx.guild.categories)}`**',
			inline = True
		)

		if ctx.guild.icon:
			embed.set_thumbnail(url=ctx.guild.icon.url)
		embed.set_footer(text=str(ctx.guild.id))
		embed.timestamp = ctx.guild.created_at
		
		await ctx.send(embed=embed)


	@commands.command(
		name="userinfo",
		description="Send a user infos",
		usage="<@member>"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def userinfo(self, ctx, member: discord.Member):
		voice_state = None if not member.voice else member.voice.channel
		role = member.top_role.name
		acc_created = member.created_at.__format__('Date: %A, %d. %B %Y Time: %H:%M:%S')
		server_join = member.joined_at.__format__('Date: %A, %d. %B %Y Time: %H:%M:%S')
		if role == "@everyone":
			role = None
		embed = discord.Embed(
			title = f"**User Info**",
			color = discord.Colour.blue()
		)
		embed.add_field(
			name = '`👤` Displayed Server Name',
			value = member.mention,
			inline = True
		)
		embed.add_field(
			name = '`👤` User Name',
			value = f"`{member.name}`",
			inline = True
		)
		embed.add_field(
			name = '`🪪` User ID',
			value = f"`{member.id}`",
			inline = False
		)
		embed.add_field(
			name = '`✅` Robot?',
			value = f"`{member.bot}`",
			inline = True
		)
		embed.add_field(
			name = '`🔊` Is in voice',
			value = f"**In:** `{voice_state}`",
			inline = True
		)
		embed.add_field(
			name = '`👑` Highest Role',
			value = f"`{role}`",
			inline = True
		)
		embed.add_field(
			name = '`📆` Account Created',
			value = f"`{acc_created}`",
			inline = False
		)
		embed.add_field(
			name = '`📆` Join Server Date',
			value = f"`{server_join}`",
			inline = False
		)
		embed.set_thumbnail(url=member.avatar)
		await ctx.send(embed=embed)


	@commands.command(
		name="dictionary",
		description="Tells you the meaning of a word",
		usage="<term>"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def dictionary(self, ctx, term):
		url = f"https://api.urbandictionary.com/v0/define?term={term}"
		response = requests.get(url).json()
		if not "list" in response:
			raise Exception("Unable to complete the request")
		
		if not response["list"]:
			embed = discord.Embed(
				title = "Error: No definitions found for the specified word or phrase",
				color = discord.Color.red()
			)

			await ctx.send(embed=embed)
			return
		
		definition = str(response["list"][0]["definition"])
		example = str(response["list"][0]["example"])
		
		embed = discord.Embed(
			title = "`📓` Dictionary",
			color = discord.Colour.green()
		)
		embed.add_field(
			name = "Definition",
			value = definition,
			inline = False
		)
		embed.add_field(
			name = "Example",
			value = example,
			inline = False
		)
		embed.set_footer(text="Urban Dictionary API")

		await ctx.send(embed=embed)


	@commands.command(
		name="emoji_info",
		description="Tells you the information of a custom emoji",
		usage="<customemoji>"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def emoji_info(self, ctx, emoji: discord.Emoji):
		if not emoji or emoji.guild == None:
			embed = discord.Embed(
				title = "Please send a valid custom emoji",
				color = discord.Colour.red()
			)
			await ctx.send(embed=embed)
			return

		response_emoji = await emoji.guild.fetch_emoji(emoji.id)
		
		if response_emoji.user == None or response_emoji.guild == None:
			raise Exception("Invalid user or guild")
		
		is_managed = "Yes" if response_emoji.managed else "No" 
		is_animated = "Yes" if response_emoji.animated else "No"
		requires_colons = "Yes" if response_emoji.require_colons else "No"
		creation_time = response_emoji.created_at.strftime("%b %d %Y")
		can_use_emoji = "Everyone" if not response_emoji.roles else "".join(role.name for role in response_emoji.roles)
		name = response_emoji.name
		id_emoji = response_emoji.id
	
		embed = discord.Embed(title="Custom emoji info", colour=discord.Colour.blue())
		embed.add_field(
			name = "`📜` Name",
			value=f"`{name}`",
			inline=True
		)
		embed.add_field(
			name = "`🪪` Id",
			value = f"`{id_emoji}`",
			inline=True
		)
		
		embed.add_field(name="", value=f"", inline=False)

		embed.add_field(
			name = "`📄` Guild name",
			value = f"`{response_emoji.guild.name}`",
			inline = True
		)
		embed.add_field(
			name = "`👤` Author",
			value = f"`{response_emoji.user.name}`",
			inline = True
		)

		embed.add_field(
			name = "`📆` Time Created",
			value = f"`{creation_time}`",
			inline = False
		)
	
		embed.add_field(
			name = "`📚` Animated",
			value = f"`{is_animated}`",
			inline = True
		)
		embed.add_field(
			name = "`🗝️` Managed",
			value = f"`{is_managed}`",
			inline = True
		)
		embed.add_field(
			name = "`🧱` Requires colons",
			value = f"`{requires_colons}`",
			inline = True
		)
	
		embed.add_field(
			name = "`👤` Usable by",
			value = f"`{can_use_emoji}`",
			inline = False
		)
	
		embed.set_thumbnail(url=response_emoji.url)
		await ctx.send(embed=embed)



async def setup(client: commands.Bot) -> None:
	await client.add_cog(Utility(client))