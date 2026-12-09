import discord
from discord import app_commands
from discord.ext import commands

import random, io

from PIL import Image, ImageDraw, ImageFont
from config import Config as config
from database import Database

class Verify(commands.Cog,
		name="Verify",
		description="Commands used to set up/remove a verification system",
		group_extras = {
			"emoji": "🎫",
			"color": discord.Color.gold()
		}
	):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client

	async def cog_load(self) -> None:
		self.client.add_view(self.OpenVerifyView())
		self.client.add_view(self.CaptchaButton(None))

	@commands.Cog.listener()
	async def on_guild_remove(self, guild):
		Database.Verify.removeServer(guild)


	class CaptchaModal(discord.ui.Modal):
		a = discord.ui.TextInput(
			label = 'Captcha text',
			max_length = 6,

			required = True
		)

		def __init__(self, text):
			self.text = text
			super().__init__(title='Captcha')

		async def on_submit(self, interaction: discord.Interaction):
			if not interaction.guild:
				raise app_commands.errors.NoPrivateMessage()
			
			if not Database.Verify.checkGuild(interaction.guild.id):
				raise app_commands.errors.CheckFailure("The Verification System has not been configured on this server.")
			
			response = self.children[0]

			if not isinstance(response, discord.ui.TextInput):
				raise app_commands.errors.CheckFailure("Invalid UI Input")

			response = str(response.value)
			text = str(self.text)
			
			if not response.lower() == text.lower():
				raise app_commands.errors.CheckFailure("Wrong Captcha")

			role_id = Database.Verify.getRoleId(interaction.guild.id)
			role = discord.utils.get(interaction.guild.roles, id=role_id)

			if not role:
				raise app_commands.errors.CheckFailure("Missing verification role")
			
			if interaction.user is None or isinstance(interaction.user, discord.User):
				raise app_commands.errors.CheckFailure("The interaction user is invalid")

			if not role in interaction.user.roles:
				await interaction.user.add_roles(role)

			embed = discord.Embed(
				title = "Correct Captcha ✅",
				color = discord.Color.green()
			)

			await interaction.response.send_message(embed=embed, ephemeral=True)


	class CaptchaButton(discord.ui.View):
		def __init__(self, text):
			self.text = text
			super().__init__(timeout=None)

		@discord.ui.button(label=None, emoji="🖋️", style=discord.ButtonStyle.blurple, custom_id="persistant_button:captcha_open")
		async def Captcha(self, interaction: discord.Interaction, button: discord.ui.Button):
			text = self.text
			await interaction.response.send_modal(Verify.CaptchaModal(text))


	class OpenVerifyView(discord.ui.View):
		def __init__(self):
			super().__init__(timeout=None)
			self.add_item(Verify.OpenVerify(label=None))

	class OpenVerify(discord.ui.Button):
		def __init__(self,label):
			super().__init__(label=label, emoji="✅", style=discord.ButtonStyle.green, custom_id="persistant_button:verify_open")
			
		async def callback(self, interaction: discord.Interaction):
			if not interaction.guild:
				raise app_commands.errors.NoPrivateMessage()
			
			if not Database.Verify.checkGuild(interaction.guild.id):
				if interaction.message is not None:
					await interaction.message.delete()
				raise app_commands.errors.CheckFailure("The Verification System has not been configured on this server.")
				
			role_id = Database.Verify.getRoleId(interaction.guild.id)
			role = discord.utils.get(interaction.guild.roles, id=role_id)

			if interaction.user is None or isinstance(interaction.user, discord.User):
				raise app_commands.errors.CheckFailure("The interaction user is invalid")

			if role in interaction.user.roles:
				raise app_commands.errors.CheckFailure("You have already been verified")

			image = Image.new('RGB', (350, 100), (255, 255, 255))

			font = ImageFont.truetype(config.Verify.FontPath, 60)
			text = random.choice(["J3PKL2", "8QGT2V", "T3FWR6", "VF7NY2", "UPA2XZ", "I5CYWJ", "BVT6NC"])

			draw = ImageDraw.Draw(image)
			draw.text((80, 25), text, font=font, fill=(0, 0, 0))

			buffer = io.BytesIO()
			image.save(buffer, format='PNG')
			buffer.seek(0)

			file = discord.File(buffer, filename='captcha.png')

			embed = discord.Embed(title=" :robot: Captcha :white_check_mark: ", colour=discord.Color.green())
			embed.add_field(name=" :warning: Warning :warning: ", value="Write the characters in the image\nPress the button to reply", inline=True)
			embed.set_image(url="attachment://captcha.png")

			await interaction.response.send_message(file=file, embed=embed,view=Verify.CaptchaButton(text),ephemeral=True)


	class VerifyModal(discord.ui.Modal, title='Verify Setup'):
		a = discord.ui.TextInput(
			label = 'Message Title',
			placeholder = 'Message title...',
			max_length = 50,

			required = True
		)
		b = discord.ui.TextInput(
			label = 'Message Description',
			placeholder = 'Message Description...',
			max_length = 300,

			required = True,
			style = discord.TextStyle.paragraph
		)
		c = discord.ui.TextInput(
			label = 'Captcha Button Text',
			placeholder = 'Button Text...',
			max_length = 50,

			required = True
		)

		async def on_submit(self, interaction: discord.Interaction):
			if not interaction.guild:
				raise app_commands.errors.NoPrivateMessage()
			
			if not interaction.channel:
				raise app_commands.errors.NoPrivateMessage()
			
			if not isinstance(interaction.channel, discord.TextChannel):
				raise app_commands.errors.CheckFailure("This action only works in text channels.")

			if Database.Verify.checkGuild(interaction.guild.id):
				raise app_commands.errors.CheckFailure("You have already set up the verification system on this server")
			
			role = discord.utils.get(interaction.guild.roles, name="verify")
			if role is None:
				role = await interaction.guild.create_role(
					name = "verify",
					color = discord.Color.green()
				)

			Database.Verify.add(
				interaction.guild.id,
				interaction.channel.id,
				role.id
			)

			permissions = discord.PermissionOverwrite(
				view_channel = True,
				send_messages = False
			)
			await interaction.channel.set_permissions(
				role, 
				overwrite=permissions
			)

			title = self.children[0]
			description = self.children[1]
			label = self.children[2]

			if not isinstance(title, discord.ui.TextInput) or not isinstance(description, discord.ui.TextInput) or not isinstance(label, discord.ui.TextInput):
				raise app_commands.errors.CheckFailure("Invalid UI Input")
				
			embed = discord.Embed(
				title = title.value,
				description = description.value,
				color = discord.Color.green()
			)

			view = discord.ui.View(timeout=None)
			view.add_item(Verify.OpenVerify(label.value))
		
			await interaction.channel.send(embed=embed, view=view)

			embed=discord.Embed(
				title = "I have set up the Verification System in this server",
				description = f"The role for verified users is {role.mention}; you can now modify its permissions on the server.",
				color = discord.Color.green()
			)

			await interaction.response.send_message(embed=embed, ephemeral=True)


	class VerifyButton(discord.ui.View):
		def __init__(self):
			super().__init__()
			self.value = None

		@discord.ui.button(label="Add", emoji="➕", style=discord.ButtonStyle.green)
		async def add(self, interaction: discord.Interaction, button: discord.ui.Button):
			if not interaction.guild:
				raise app_commands.errors.NoPrivateMessage()

			if Database.Verify.checkGuild(interaction.guild.id):
				raise app_commands.errors.CheckFailure("The ticket system has already been set up for this server")
			
			await interaction.response.send_modal(Verify.VerifyModal())


		@discord.ui.button(label="Remove",emoji="➖", style=discord.ButtonStyle.red)
		async def remove(self, interaction: discord.Interaction, button: discord.ui.Button):
			if not interaction.guild:
				raise app_commands.errors.NoPrivateMessage()
			
			status = Database.Verify.checkGuild(interaction.guild.id)
			if not status:
				raise app_commands.errors.CheckFailure('The ticket system has not been set up for this server')
			
			role_id = Database.Verify.getRoleId(interaction.guild.id)
			channel_id = Database.Verify.getChannelId(interaction.guild.id)
			# Errore, penso serva introdurre await o un time sleep
			Database.Verify.removeServer(interaction.guild.id)

			# Send message here
			embed = discord.Embed(
				title = "The verification system is now removed from the server",
				color = discord.Color.green()
			)

			await interaction.response.send_message(embed=embed, ephemeral=True)

			role = discord.utils.get(interaction.guild.roles, id=role_id)

			if role is not None:
				for channel in interaction.guild.channels:
					overwrite_role = channel.overwrites_for(role)
					if overwrite_role.view_channel == True:
						await channel.set_permissions(interaction.guild.default_role, view_channel=True)

				await role.delete()

			channel = interaction.client.get_channel(int(channel_id))

			if channel is not None and isinstance(channel, discord.TextChannel):
				def check(msg):
					return msg.author == interaction.client.user
			
				await channel.purge(limit=30, check=check)


	@app_commands.command(
		name='verifysetup',
		description='Sets up the verification system for the server'
	)
	@app_commands.checks.has_permissions(manage_guild=True)
	@app_commands.guild_only()
	async def verifysetup(self, interaction: discord.Interaction):
		if not interaction.guild:
			raise app_commands.errors.NoPrivateMessage()
		
		embed = discord.Embed(
			title = "Verification System Setup",
			color = discord.Color.blue()
		)
		embed.add_field(
			name = "Press the green button to add the verification system from this channel",
			value = "🟢",
			inline = True
		)
		embed.add_field(
			name = "Press the red button to remove the verification system from this server",
			value = "🔴",
			inline = True
		)

		await interaction.response.send_message(embed=embed, ephemeral=True, view=self.VerifyButton())


async def setup(client: commands.Bot) -> None:
	await client.add_cog(Verify(client))