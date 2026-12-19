import discord
from discord import app_commands
from discord.ext import commands

import datetime, random, asyncio

from database import Database
from utils import BaseView

class Giveaway(commands.Cog,
		name="Giveaway",
		description="Commands used to set up a giveaway",
		group_extras = {
			"emoji": "💰",
			"color": discord.Color.gold()
		}
	):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client


	async def cog_load(self) -> None:
		self.client.add_view(self.JoinGiveawayButton())
		active_ids = Database.Giveaway.getAllIds()
		for giveaway_id in active_ids:
			asyncio.create_task(self.schedule_giveaway_end(giveaway_id))

	async def schedule_giveaway_end(self, message_id: int):
		data = Database.Giveaway.getData(message_id)
		if not data:
			return

		end_time = datetime.datetime.fromtimestamp(data["tms"], tz=datetime.timezone.utc)

		await discord.utils.sleep_until(end_time)

		data = Database.Giveaway.getData(message_id)

		if not data:
			return

		channel = self.client.get_channel(data["channel_id"])

		if not isinstance(channel, discord.TextChannel):
			Database.Giveaway.remove(message_id)
			return

		try:
			message = await channel.fetch_message(message_id)
		except discord.NotFound:
			Database.Giveaway.remove(message_id)
			return

		embed = discord.Embed(
			title="🎉 Giveaway Finished 🎉",
			color=discord.Color.gold()
		)

		if len(data["participants"]) <= 0:
			embed.description = "No one participated"
		else:
			winner_id = random.choice(data["participants"])
			embed.add_field(
				name = "Winner user:",
				value = f"<@{int(winner_id)}> 🎁",
				inline = False
			)

		embed.add_field(
			name="Prize",
			value=f"**`{data['prize']}`** 💰",
			inline = False
		)

		await message.edit(embed=embed, view=None)
		Database.Giveaway.remove(message_id)


	@app_commands.command(
		name='giveaway',
		description='Make a giveaway'
	)
	@app_commands.checks.has_permissions(manage_events=True)
	@app_commands.guild_only()
	async def giveaway(self, interaction: discord.Interaction, prize: str, year: int, month: int, day: int, hour: int, minute: int):
		if not isinstance(interaction.channel, discord.TextChannel):
			raise app_commands.errors.CheckFailure("This action only works in text channels.")
		
		current_tmp = datetime.datetime.now().timestamp()
		giveaway_tmp = datetime.datetime(year, month, day, hour, minute).timestamp()

		if current_tmp > giveaway_tmp:
			raise app_commands.errors.CheckFailure("Invalid timestamp, the given timestamp has already been exceeded.")

		embed = discord.Embed(
			description = f"# 🎉 Giveaway 🎉\nThe giveaway will start <t:{int(giveaway_tmp)}:R> 🕐\nThe prize is **`{prize}`** 💰",
			color = discord.Color.gold()
		)

		message = await interaction.channel.send(embed=embed, view=self.JoinGiveawayButton())

		Database.Giveaway.register(
			giveaway_tmp,
			prize,
			interaction.channel.id,
			message.id
		)

		asyncio.create_task(self.schedule_giveaway_end(message.id))

		embed = discord.Embed(
			title = "The giveaway has been set",
			color = discord.Color.green()
		)

		await interaction.response.send_message(embed=embed, ephemeral=True)


	class ExitGiveawayButton(BaseView):
		def __init__(self, msg_id):
			self.msg_id = msg_id
			super().__init__(timeout=None)

		@discord.ui.button(label="Exit", emoji="✖️", style=discord.ButtonStyle.red, custom_id="normal_button:giveaway_leave")
		async def giveaway_leave(self, interaction: discord.Interaction, button: discord.ui.Button):
			msg_id = self.msg_id
			status = Database.Giveaway.removeMember(msg_id, interaction.user.id)

			if not status:
				embed = discord.Embed(
					title = "You are not participating in the giveaway", 
					color = discord.Color.red()
				)

				await interaction.response.send_message(embed=embed, ephemeral=True)
				return
			
			embed = discord.Embed(
				title = "You have been removed from the giveaway",
				color = discord.Color.red()
			)

			await interaction.response.send_message(embed=embed,ephemeral=True)


	class JoinGiveawayButton(BaseView):
		def __init__(self):
			super().__init__(timeout=None)

		@discord.ui.button(label="Join", emoji="🎉", style=discord.ButtonStyle.blurple, custom_id="persistant_button:giveaway_join")
		async def giveaway_join(self, interaction: discord.Interaction, button: discord.ui.Button):
			if not interaction.message:
				raise app_commands.errors.CheckFailure("The original message was not found")
			
			giveaway_tmp = Database.Giveaway.getTimestamp(interaction.message.id)

			current_tmp = datetime.datetime.now().timestamp()

			if (giveaway_tmp - current_tmp) <= 0:
				raise app_commands.errors.CheckFailure("The giveaway has ended")
			
			status = Database.Giveaway.addMember(interaction.message.id, interaction.user.id)
			
			if not status:
				embed = discord.Embed(
					title="You already joined the giveaway, if you wish to opt out, press the button.",
					color=discord.Color.gold()
				)
				
				await interaction.response.send_message(embed=embed, view=Giveaway.ExitGiveawayButton(interaction.message.id), ephemeral=True)		
				return
			
			embed = discord.Embed(
				title = "You have been added to the giveaway",
				color = discord.Color.green()
			)

			await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(client: commands.Bot) -> None:
	await client.add_cog(Giveaway(client))