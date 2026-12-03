# main.py
from discord.ext import commands, tasks
from discord import app_commands
import discord

import asyncio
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


@tasks.loop(seconds=60)
async def change_status():
	await client.change_presence(
		status = discord.Status.online,
		activity = discord.Activity(
			type = discord.ActivityType.watching,
			name = f"{len(client.guilds)} Servers"
		)
	)


@client.event
async def setup_hook() -> None:
	for extension in EXTENSIONS:
		try:
			await client.load_extension(extension)
			print(f'{extension} extension loaded.')
		except Exception as e:
			print(f'Failed to load {extension} extension: {e}')


@client.tree.command(
	name="help",
	description = "Shows the list of commands"
)
async def help(interaction: discord.Interaction):
	await interaction.response.send_message(view=HelpDropdownView(), ephemeral=True)


class HelpDropdownView(discord.ui.View):
	def __init__(self):
		super().__init__()
		self.add_item(HelpDropdown())
		
class HelpDropdown(discord.ui.Select):
	def __init__(self):
		options = []

		cogs = client.cogs.items()
		for name, cog in cogs:
			emoji = cog.__cog_group_extras__.get("emoji")

			options.append(
				discord.SelectOption(
					label = name,
					description= cog.description,
					emoji = emoji,

					value = name
				)
			)

		super().__init__(placeholder='Choose help section...', min_values=1, max_values=1, options=options)

	async def callback(self, interaction: discord.Interaction):
		if len(self.values) < 0:
			raise Exception("Invalid number of values")
		
		cog = client.get_cog(self.values[0])
		if cog == None:
			raise Exception("No cog was found")
		
		embeds = []

		# Prefix Commands
		commands = cog.get_commands()
		n = len(commands)

		embed = discord.Embed(
			title = f"Prefix commands",
			color = cog.__cog_group_extras__.get('color', discord.Color.dark_gray())
		)

		if n > 0:
			for command in commands:
				embed.add_field(
					name = f"`{client.command_prefix}{command.name}`",
					value = f"-# {command.usage}\n{command.description}"
				)
			fillers = (3 - (n % 3)) % 3
			for i in range(fillers):
				embed.add_field(
					name = "",
					value = ""
				)
			embeds.append(embed)

		# Slash Commands
		commands = cog.get_app_commands()
		n = len(commands)

		embed = discord.Embed(
			title = f"Slash commands",
			color = cog.__cog_group_extras__.get('color', discord.Color.dark_gray())
		)

		if n > 0:
			for command in commands:
				embed.add_field(
					name = f"`/{command.name}`",
					value = f"{command.description}"
				)
			fillers = (3 - (n % 3)) % 3
			for i in range(fillers):
				embed.add_field(
					name = "",
					value = ""
				)
			embeds.append(embed)


		if not len(embeds) > 0:
			raise app_commands.errors.CheckFailure("Not enough data to generate the help embed")

		await interaction.response.edit_message(embeds=embeds, view=self.view)


client.run(config.token)