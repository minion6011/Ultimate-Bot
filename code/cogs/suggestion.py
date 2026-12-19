import discord
from discord import app_commands
from discord.ext import commands

import typing
from typing import Literal

from utils import message_exists, BaseView
from database import Database

class Suggestion(commands.Cog,
		name="Suggestion",
		description="Commands used to manage and use the suggestion system",
		group_extras = {
			"emoji": "📨",
			"color": discord.Color.blue()
		}
	):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client
	
	async def cog_load(self) -> None:
		self.client.add_view(self.SuggestionButtons())
	

	@commands.Cog.listener()
	async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
		if not isinstance(channel, discord.TextChannel):
			return
		Database.Suggestion.remove(channel)


	@commands.Cog.listener()
	async def on_guild_remove(self, guild: discord.Guild):
		for channel in guild.text_channels:
			Database.Suggestion.remove(channel)
		

	@app_commands.command(
		name='suggestions_add',
		description='Adds the suggestion system'
	)
	@app_commands.guild_only()
	@app_commands.checks.has_permissions(manage_channels=True)
	async def suggestions_add(self, interaction: discord.Interaction, suggestion_channel: discord.TextChannel, result_channel: discord.TextChannel):
		status = Database.Suggestion.add(suggestion_channel, result_channel)

		if not status:
			raise app_commands.errors.CheckFailure("This channel is already been setted up for suggestions.")
		
		embed = discord.Embed(
			title = "I setted up the suggestion system",
			color = discord.Color.green()
		)
		await interaction.response.send_message(embed=embed, ephemeral=True)


	@app_commands.command(
		name='suggestions_remove',
		description='Removes the suggestion system'
	)
	@app_commands.guild_only()
	@app_commands.checks.has_permissions(manage_channels=True)
	async def suggestions_remove(self, interaction: discord.Interaction, suggestion_channel: discord.TextChannel):
		status = Database.Suggestion.remove(suggestion_channel)

		if not status:
			raise app_commands.errors.CheckFailure("This channel has not been set up to receive suggestions.")
		
		embed = discord.Embed(
			title = "I removed the suggestion system from the selected channel",
			color = discord.Color.green()
		)
		await interaction.response.send_message(embed=embed, ephemeral=True)


	@app_commands.command(
		name='suggest',
		description='Sends a suggestion in the current channel (if setted up)'
	)
	@app_commands.guild_only()
	async def suggest(self, interaction: discord.Interaction, suggestion: str):
		if not isinstance(interaction.channel, discord.TextChannel):
			raise app_commands.errors.CheckFailure("This command can only be executed inside of valid suggestion channels.")

		if not isinstance(interaction.user, discord.Member):
			raise app_commands.errors.NoPrivateMessage()

		if not Database.Suggestion.checkChannel(interaction.channel):
			raise app_commands.errors.CheckFailure("This command can only be executed inside of suggestion channels.")

		embed = discord.Embed(
			title = f"""
Submitter:
`{interaction.user.name}`

Suggestion:
`{suggestion}`
			""",
			description = """
**Suggestion votes:**
✅ = `0`\n❌ = `0`
			""",
			color = discord.Color.dark_gold()
		)
		embed.set_thumbnail(url=interaction.user.avatar)

		message = await interaction.channel.send(embed=embed, view=Suggestion.SuggestionButtons())

		embed = message.embeds[0]
		embed.set_footer(text=f"Suggestion id: {message.id}")

		await message.edit(embed=embed)

		await message.create_thread(
			name=f"{interaction.user.name} Suggestion",
		)

		if not isinstance(message, discord.Message):
			await message.delete() # Could generate an error
			raise app_commands.errors.AppCommandError("An invalid suggestion message was sent.")

		status = Database.Suggestion.addSuggestion(
			interaction.channel,
			interaction.user,
			message, 
			suggestion
		)

		if not status:
			await message.delete()
			raise app_commands.errors.AppCommandError("An invalid suggestion message sented to the DB.")
		
		embed = discord.Embed(
			title = "I created your suggestion",
			color = discord.Color.green()
		)

		await interaction.response.send_message(embed=embed, ephemeral=True)


	class SuggestionButtons(BaseView):
		def __init__(self):
			super().__init__(timeout=None)

		@discord.ui.button(label=None, emoji="✅", style=discord.ButtonStyle.green, custom_id='persistant_button:suggestion_up')
		async def suggestion_up(self, interaction: discord.Interaction, button: discord.ui.Button):
			if not interaction.message:
				raise ValueError("Invalid suggestion message")

			if not isinstance(interaction.channel, discord.TextChannel):
				await interaction.message.delete()
				raise Exception("This action can only be executed inside of valid suggestion channels.")
		
			if not isinstance(interaction.message, discord.Message):
				await interaction.message.delete() # Could generate an error
				raise ValueError("Invalid suggestion message.")

			if not isinstance(interaction.user, discord.Member):
				raise app_commands.errors.NoPrivateMessage()
			
			votes = Database.Suggestion.addVote(
				interaction.channel,
				interaction.message,
				"positive", 
				interaction.user
			)

			if not len(interaction.message.embeds) > 0:
				raise ValueError("Invalid suggestion message.")

			embed = interaction.message.embeds[0]
			embed.description = f"""
**Suggestion votes:**
✅ = `{len(votes["positive"])}`\n❌ = `{len(votes["negative"])}`
			"""

			await interaction.message.edit(embed=embed)

			embed = discord.Embed(
				title = "I upvoted the suggestion ✅",
				color = discord.Color.green()
			)
			
			await interaction.response.send_message(embed=embed, ephemeral=True)

		@discord.ui.button(label=None, emoji="✖️", style=discord.ButtonStyle.red, custom_id='persistant_button:suggestion_down')
		async def suggestion_down(self, interaction: discord.Interaction, button: discord.ui.Button):
			if not interaction.message:
				raise ValueError("Invalid suggestion message.")

			if not isinstance(interaction.channel, discord.TextChannel):
				await interaction.message.delete()
				raise Exception("This action can only be executed inside of valid suggestion channels.")
		
			if not isinstance(interaction.message, discord.Message):
				await interaction.message.delete() # Could generate an error
				raise ValueError("Invalid suggestion message.")

			if not isinstance(interaction.user, discord.Member):
				raise app_commands.errors.NoPrivateMessage()
			
			votes = Database.Suggestion.addVote(
				interaction.channel,
				interaction.message,
				"negative",
				interaction.user
			)

			if not len(interaction.message.embeds) > 0:
				raise ValueError("Invalid suggestion message.")

			embed = interaction.message.embeds[0]
			embed.description = f"""
**Suggestion votes:**
✅ = `{len(votes["positive"])}`\n❌ = `{len(votes["negative"])}`
			"""

			await interaction.message.edit(embed=embed)

			embed = discord.Embed(
				title = "I downvoted the suggestion ❌",
				color = discord.Color.red()
			)
			
			await interaction.response.send_message(embed=embed, ephemeral=True)


	@app_commands.command(
		name='suggestion_result',
		description='Decide the result of a suggestion'
	)
	@app_commands.guild_only()
	@app_commands.checks.has_permissions(manage_channels=True)
	async def suggestion_result(self, interaction: discord.Interaction, action: Literal["approve", "deny"], id: str):
		"""
		Know issues
		If a message exist in the DB but it was deleted from the chat it will remain in the DB
		"""
		if not isinstance(interaction.channel, discord.TextChannel):
			raise Exception("This action can only be executed inside of valid suggestion channels.")
		
		message = await interaction.channel.fetch_message(int(id))

		if message is None or not isinstance(message, discord.Message):
			raise app_commands.errors.CheckFailure("Invalid suggestion message id.")
		
		status = Database.Suggestion.checkSuggestion(interaction.channel, message)

		if not status:
			raise app_commands.errors.CheckFailure("Invalid suggestion message or channel, this command can only be executed inside the suggestion channel.")

		result_channel_id = Database.Suggestion.getResult(interaction.channel)

		if interaction.guild is None:
			raise app_commands.errors.NoPrivateMessage()

		result_channel = interaction.guild.get_channel(result_channel_id)

		if not isinstance(result_channel, discord.TextChannel):
			raise app_commands.errors.CheckFailure("Invalid result channel.")

		if action == "approve":
			action_embed = "Approved"
			color = discord.Color.green()
		else: # action == "deny"
			action_embed = "Denied"
			color = discord.Color.red()
		
		if not len(message.embeds) > 0:
			raise app_commands.CheckFailure("Invalid suggestion message.")

		embed = message.embeds[0]

		if not embed.title:
			raise app_commands.CheckFailure("Invalid suggestion message.")
		
		embed.set_footer(
			text = f"{action_embed} by {interaction.user.name}"
		)

		if not interaction.guild.icon == None:
			embed.set_author(
				name = interaction.guild.name,
				icon_url = interaction.guild.icon.url
			)

		embed.color = color

		await result_channel.send(embed=embed)

		Database.Suggestion.removeSuggestionByMessage(message)
		await message.delete()

		embed = discord.Embed(
			title = f"The selected suggestion was {action_embed.lower()}.",
			color = color
		)

		await interaction.response.send_message(embed=embed, ephemeral=True)


	@suggestion_result.autocomplete("id")
	async def suggestion_result_autocomplete(self, interaction: discord.Interaction, current: str) -> typing.List[app_commands.Choice[str]]:
		if not isinstance(interaction.channel, discord.TextChannel):
			return []

		suggestions = Database.Suggestion.getChannelSuggestionIds(interaction.channel)

		query = current.strip().lower()

		autocomplete: typing.List[app_commands.Choice[str]] = []

		for sug_id, name in suggestions:
			message = interaction.channel.get_partial_message(sug_id)
			status = await message_exists(interaction.channel, message)
			if not status:
				Database.Suggestion.removeSuggestionByMessage(message)
				continue

			label = f"{name} | {sug_id}"

			if not query or query in sug_id or query in name.lower():
				autocomplete.append(
					app_commands.Choice(
						name = label[:100],
						value = sug_id,
					)
				)

			if len(autocomplete) == 25:
				break

		return autocomplete

async def setup(client: commands.Bot) -> None:
	await client.add_cog(Suggestion(client))