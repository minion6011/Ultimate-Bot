import discord
from discord import app_commands
from discord.ext import commands

import datetime, psutil, requests
from deep_translator import GoogleTranslator, MyMemoryTranslator

from config import Config as config

class Utility(commands.Cog,
		name="Utility",
        description = "General utility and server info commands.",
        group_extras = {
            "emoji": "📊",
			"color": discord.Color.blurple()
        }
	):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client
	
	async def cog_load(self) -> None:
		self.userinfo_ctx = app_commands.ContextMenu(
			name='Get User Info',
			callback=self.userinfo_ctxm,
		)
		self.client.tree.add_command(self.userinfo_ctx)
	
		self.traslate_ctx = app_commands.ContextMenu(
			name='Traslate message',
			callback=self.traslate_ctxm,
		)
		self.client.tree.add_command(self.traslate_ctx)

	async def cog_unload(self) -> None:
		self.client.tree.remove_command(self.userinfo_ctx.name, type=self.userinfo_ctx.type)

	@app_commands.guild_only()
	async def userinfo_ctxm(self, interaction: discord.Interaction, message: discord.Message):
		if isinstance(message.author, discord.User):
			raise app_commands.errors.NoPrivateMessage()
		
		embed = self.getUserInfo(message.author)
		
		await interaction.response.send_message(embed=embed, ephemeral=True)
	
	async def traslate_ctxm(self, interaction: discord.Interaction, message: discord.Message):
		await interaction.response.send_message(view=Utility.LanguageDropdownView(message.content), ephemeral=True)
	
	
	def getUserInfo(self, member: discord.Member) -> discord.Embed:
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
		return embed


	class LanguageDropdownView(discord.ui.View):
		def __init__(self, text: str):
			super().__init__()
			self.add_item(Utility.LanguageDropdown(text))
			
	class LanguageDropdown(discord.ui.Select):
		def __init__(self, text: str):
			self.text = text
			options = [
					discord.SelectOption(label='Italiano', emoji="🇮🇹", value="italian"),
					discord.SelectOption(label='English', emoji="🇬🇧", value="english"),
					discord.SelectOption(label='Español', emoji="🇪🇸", value="spanish"),
					discord.SelectOption(label='Русский', emoji="🇷🇺", value="russian"),
					discord.SelectOption(label='简体中文', emoji="🇨🇳", value="chinese simplified")
				]
			
			super().__init__(placeholder='Select language...', min_values=1, max_values=1, options=options)

		async def callback(self, interaction: discord.Interaction):
			text = self.text
			lang = self.values[0]
			if len(text) > 1900:
				embed = discord.Embed(title="The text max lenght is 1900 characters", color=discord.Color.red())
				await interaction.response.edit_message(embed=embed, view=None)
				return
			
			source = ""
			try: # Will fail most of the time
				# Note: consider removing
				source = "auto"
				res = GoogleTranslator(source=source, target=lang).translate(text)
			except Exception:
				source = "english"
				res = MyMemoryTranslator(source=source, target=lang).translate(text)
			await interaction.response.defer(thinking=False)
			await interaction.edit_original_response(content=f"> {source.capitalize()} **=>** {lang.capitalize()}\n```{res}```", view=None)


	@commands.command(
		name="userinfo",
		description="Send a user infos",
		usage="<@member>"
	)
	@commands.guild_only()
	@commands.cooldown(1, 5, commands.BucketType.user)
	async def userinfo(self, ctx, member: discord.Member):
		embed = self.getUserInfo(member)

		await ctx.send(embed=embed, delete_after=config.WDT)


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

		await ctx.send(embed=embed, delete_after=config.WDT)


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
		
		await ctx.send(embed=embed, delete_after=config.WDT)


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
			raise commands.errors.CheckFailure("Unable to complete the request")
		
		if not response["list"]:
			embed = discord.Embed(
				title = "Error: No definitions found for the specified word or phrase",
				color = discord.Color.red()
			)

			await ctx.send(embed=embed, delete_after=config.EDT)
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

		await ctx.send(embed=embed, delete_after=config.WDT)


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
			await ctx.send(embed=embed, delete_after=config.EDT)
			return

		response_emoji = await emoji.guild.fetch_emoji(emoji.id)
		
		if response_emoji.user == None or response_emoji.guild == None:
			raise commands.errors.CheckFailure("Invalid user or guild")
		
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
		await ctx.send(embed=embed, delete_after=config.WDT)



async def setup(client: commands.Bot) -> None:
	await client.add_cog(Utility(client))