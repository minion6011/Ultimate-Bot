import discord
from discord.ext import commands, tasks
from discord.ext.commands import has_permissions, CheckFailure, NoPrivateMessage
from discord.utils import get
import random #random exractor - captcha-image-text
from random import choice #random exractor
import asyncio #time - music-bot
from requests import get #https
import json #htpps
import psutil
from discord import ui #discord-ui
from discord import app_commands #discord-slash - discord-ui
import typing #suggestion
import string #suggestion
from datetime import datetime as dt #giveaway Bot


# - Mini Config

# Basic Info
prefix = data["command_prefix"]
footer_testo = data["footer_embed"]
token_json = data["discord_token"]

# Id List
my_id = [0, 0]

# Channel List
stalkid = 0
errorchannel = 0
statuschannel = 0
reportbugchannel = 0

# Database
giveaway_database = "giveaway_data.json"
database_ticket = "ticket_channels.json"
database_verify = "verify_channels.json"
database_suggestion = "suggestion_data.json"
error_log_file = "log.txt"

# Timeout (Anti-Ratelimit)
timeout_time_ticket = 5
timeout_time_suggestion = 5
timeout_time_automod = 2
generic_error_delete_after_time = 4

#-----------Client--------------#

class PersistentViewBot(commands.Bot): 
	def __init__(self):
		intents = discord.Intents.default()
		intents.members = True
		intents.message_content = True

		super().__init__(command_prefix=prefix, intents=intents, case_insensitive=True)
	async def setup_hook(self) -> None:
		slash_sync = await self.tree.sync() # - slash 
		print(f"Synced app command (tree) {len(slash_sync)}.") # - slash 

		# - Verify Button
		view_verify_open = discord.ui.View(timeout=None)
		view_verify_open.add_item(Open_Verify(label=None))
		self.add_view(view_verify_open)
		self.add_view(Captcha_Button(None))

		# - Suggestion Button
		self.add_view(Suggestion_Button())


client = PersistentViewBot() 

is_me = commands.check(lambda ctx: ctx.author.id in my_id)

client.remove_command('help')

# - global setup

global captcha_text
captcha_text = None


#-----------Events--------------#


@client.event
async def on_guild_channel_delete(channel):
		channel_id = channel.id

		# Dati Ticket
		with open(database_ticket, 'r') as f:
			dati_ticket = json.load(f)

		if channel_id in dati_ticket: #Check Ticket
			del dati_ticket[str(channel_id)]
			with open(database_ticket, 'w') as f:
				json.dump(dati_ticket, f)

		# Dati Verify
		with open(database_verify, 'r') as f:
			dati_verify = json.load(f)
		if str(channel.guild.id) in dati_verify: 
			if str(channel_id) in dati_verify[str(channel.guild.id)]["v_channel"]:
				del dati_verify[str(channel.guild.id)]
				with open(database_verify, 'w') as f:
					json.dump(dati_verify, f)
				try:
					r_id = int(dati_verify[str(channel_id)]["r_id"])
					if discord.utils.get(channel.guild.roles, id=r_id):
						try:
							role_id = discord.utils.get(channel.guild.roles, id=r_id)

							#channel - restore
							for channel in channel.guild.channels:

								role_ver = discord.utils.get(channel.guild.roles, id=role_id)

								overwrite_role = channel.overwrites_for(role_ver)
								if overwrite_role.view_channel == True:
									await channel.set_permissions(channel.guild.default_role, view_channel=True)

							role = discord.utils.get(channel.guild.roles, name="verify")
							await role.delete()
						except:
							pass
				except:
					pass



#----------Commands--------#


@commands.cooldown(1, 5, commands.BucketType.user)
@client.command()
@commands.guild_only()
async def help_command(ctx):
	embed = discord.Embed(title=f"`?help` has been disabled\nTry using </help:{slash_help_id}>", color=discord.Color.greyple())
	embed.set_footer(text=footer_testo)
	await ctx.send(embed=embed, delete_after=10)


#--Slash

#------------Suggestion-------#
				

def random_txt(length):
	letters = string.ascii_letters
	result_str = ''.join(random.choice(letters) for i in range(length))
	return result_str





@client.tree.command(name="deny", description = "Deny a suggestion")
async def deny(interaction: discord.Interaction, id:str,response:str):
	if interaction.user.guild_permissions.manage_channels:
		await asyncio.sleep(0.5)
		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)
		id_c = str(interaction.channel.id)
		id_c_s_i = str(id)
		if id_c in c_dati:
			id_c_s = str(c_dati[id_c])
			if id_c_s_i in id_c_s:
				id_c_s_n = len(c_dati[id_c]["dati"])
				for i in range(id_c_s_n):
					if id_c_s_i in c_dati[id_c]["dati"][i]["id_c"]:
	
							vote_p = c_dati[id_c]["dati"][i]["pos"]
							vote_n = c_dati[id_c]["dati"][i]["neg"]
							title = c_dati[id_c]["dati"][i]["title"]
							sugg_user_id = c_dati[id_c]["dati"][i]["id_u"]
							id_m = c_dati[id_c]["dati"][i]["id_m"]
							ris_id = c_dati[id_c]["ris_channel"]
							channel_ris = client.get_channel(int(ris_id))
							user = await client.fetch_user(sugg_user_id)
							
							channel = client.get_channel(int(id_c))
							await channel.delete_messages([discord.Object(id=int(id_m))])
							
							embed_a = discord.Embed(title="**I denied that suggestion ❌**", color=discord.Color.red())
							await interaction.response.send_message(embed=embed_a, ephemeral=True)
				
							
							embed = discord.Embed(title=None, description=f"**Results:**\n**✅ = `{vote_p}`**\n**❌ = `{vote_n}`**\n\n**Submitter:**\n{user.mention}\n\n**Approved by:**\n{interaction.user.mention}\n\n**Title:**\n`{title}`\n\n**Response:**\n`{response}`", color=discord.Color.red())
							if not interaction.guild.icon == None:
								embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url)
							embed.set_thumbnail(url=user.avatar)
							await channel_ris.send(embed=embed)
							del c_dati[id_c]["dati"][i]
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)
			else:
				embed_e2 = discord.Embed(title="Error: The selected suggestion does not exist", color=discord.Color.red())
				await interaction.response.send_message(embed=embed_e2,ephemeral=True)            
		else:
			embed_e1 = discord.Embed(title="Error: This channel does not have a recommendation system set up \n(try using the command in the channel where recommendations can be made)", color=discord.Color.red())
			await interaction.response.send_message(embed=embed_e1,ephemeral=True)
	else:
		embed = discord.Embed(title='Error: You need the permission to use this command `"manage channels"`', color=discord.Color.red())
		await interaction.response.send_message(embed=embed, ephemeral=True)
				 
	
	
@deny.autocomplete("id")
async def deny_autocomplete(interaction: discord.Interaction, current:str) -> typing.List[app_commands.Choice[str]]:
	with open(database_suggestion, 'r') as f:
		c_dati = json.load(f)
		
	id_c = str(interaction.channel.id)
	
	if id_c in c_dati:
		id_s = []
		id_c_s_n = len(c_dati[id_c]["dati"])
		for i in range(id_c_s_n):
			id_s_i = str(c_dati[id_c]["dati"][i]["id_c"])
			id_s.append(app_commands.Choice(name=id_s_i, value=id_s_i))
		return id_s
	else:
		id_s_i = None
		id_s.append(app_commands.Choice(name=id_s_i, value=id_s_i))
		return id_s_i
				
				
				
				


@client.tree.command(name="approve", description = "Approve a suggestion")
async def approve(interaction: discord.Interaction, id:str,response:str):
	if interaction.user.guild_permissions.manage_channels:
		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)
		id_c = str(interaction.channel.id)
		id_c_s_i = str(id)
		if id_c in c_dati:
			id_c_s = str(c_dati[id_c])
			if id_c_s_i in id_c_s:
				id_c_s_n = len(c_dati[id_c]["dati"])
				for i in range(id_c_s_n):
					if id_c_s_i in c_dati[id_c]["dati"][i]["id_c"]:
	
							vote_p = c_dati[id_c]["dati"][i]["pos"]
							vote_n = c_dati[id_c]["dati"][i]["neg"]
							title = c_dati[id_c]["dati"][i]["title"]
							sugg_user_id = c_dati[id_c]["dati"][i]["id_u"]
							id_m = c_dati[id_c]["dati"][i]["id_m"]
							ris_id = c_dati[id_c]["ris_channel"]
							channel_ris = client.get_channel(int(ris_id))
							user = await client.fetch_user(sugg_user_id)
							
							channel = client.get_channel(int(id_c))
							await channel.delete_messages([discord.Object(id=int(id_m))])
							
							embed_a = discord.Embed(title="**I approved that suggestion ✅**", color=discord.Color.green())
							await interaction.response.send_message(embed=embed_a, ephemeral=True)
				
							
							embed = discord.Embed(title=None, description=f"**Results:**\n**✅ = `{vote_p}`**\n**❌ = `{vote_n}`**\n\n**Submitter:**\n{user.mention}\n\n**Approved by:**\n{interaction.user.mention}\n\n**Title:**\n`{title}`\n\n**Response:**\n`{response}`", color=discord.Color.green())
							if not interaction.guild.icon == None:
								embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url)
							embed.set_thumbnail(url=user.avatar)
							await channel_ris.send(embed=embed)
							del c_dati[id_c]["dati"][i]
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)
			else:
				embed_e2 = discord.Embed(title="Error: The selected suggestion does not exist", color=discord.Color.red())
				await interaction.response.send_message(embed=embed_e2,ephemeral=True)            
		else:
			embed_e1 = discord.Embed(title="Error: This channel does not have a recommendation system set up \n(try using the command in the channel where recommendations can be made)", color=discord.Color.red())
			await interaction.response.send_message(embed=embed_e1,ephemeral=True)
	else:
		embed = discord.Embed(title='Error: You need the permission to use this command `"manage channels"`', color=discord.Color.red())
		await interaction.response.send_message(embed=embed, ephemeral=True)
				 
	
	
@approve.autocomplete("id")
async def approve_autocomplete(interaction: discord.Interaction, current:str) -> typing.List[app_commands.Choice[str]]:
	with open(database_suggestion, 'r') as f:
		c_dati = json.load(f)
		
	id_c = str(interaction.channel.id)
	
	if id_c in c_dati:
		id_s = []
		id_c_s_n = len(c_dati[id_c]["dati"])
		for i in range(id_c_s_n):
			id_s_i = str(c_dati[id_c]["dati"][i]["id_c"])
			id_s.append(app_commands.Choice(name=id_s_i, value=id_s_i))
		return id_s
	else:
		id_s_i = None
		id_s.append(app_commands.Choice(name=id_s_i, value=id_s_i))
		return id_s_i
				
					


@client.tree.command(name="suggest", description = "Create a suggestion in this channel")
async def suggest(interaction: discord.Interaction, suggestion:str):
	with open(database_suggestion, 'r') as f:
		c_dati = json.load(f)
	if str(interaction.channel.id) in c_dati: 
		title=suggestion
		id_suggestion = random_txt(10)
		channel_id = interaction.channel.id
		user_id = interaction.user.id

		embed = discord.Embed(title=f"**Submitter:**\n`{interaction.user.name}`\n\n**Suggestion:**\n`{title}`\n\n**Suggestion votes:**\n**✅ = `0`**\n**❌ = `0`**", color=discord.Color.dark_gold())
		embed.set_thumbnail(url=interaction.user.avatar)
		embed.set_footer(text=f"Suggestion id: {id_suggestion}")
		message = await interaction.channel.send(embed=embed, view=Suggestion_Button())
		await message.create_thread(name=f"{interaction.user.display_name} Suggestion",reason=f"Opening of {interaction.user.display_name} Suggestion thread")
		id_message = message.id
		
		embed = discord.Embed(title="**I created your suggestion**", color=discord.Color.green())
		await interaction.response.send_message(embed=embed, ephemeral=True)
		

		new_data = {
			"id_c": f"{id_suggestion}",
			"id_m": f"{id_message}",
			"id_u": f"{user_id}",
			"title": f"{title}",
			"p_pos": [],
			"p_neg": [],
			"pos": 0,
			"neg": 0
			}
		
		c_dati[str(channel_id)]["dati"].append(new_data)

		with open(database_suggestion, 'w') as f:
			json.dump(c_dati, f)
	else:
		embed_r = discord.Embed(title="Error: This channel does not have a Suggestion System", color=discord.Color.red())
		await interaction.response.send_message(embed=embed_r,ephemeral=True)




class Suggestion_Button(discord.ui.View):
	def __init__(self):
		super().__init__(timeout=None)

	@discord.ui.button(label=None, emoji="✅", style=discord.ButtonStyle.green, custom_id='persistant_button:suggestion_up')
	async def suggestion_up(self, interaction: discord.Interaction, button: discord.ui.Button):
		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)

		id_c = str(interaction.channel.id)
		id_m = str(interaction.message.id) 
		if id_c in c_dati:
			id_c_s_n = len(c_dati[id_c]["dati"])
			id_c_s = str(c_dati[id_c])
			if id_m in id_c_s:
				for i in range(id_c_s_n):
					if id_m in c_dati[id_c]["dati"][i]["id_m"]:
						id_s = c_dati[id_c]["dati"][i]


						user = str(interaction.user.id)
						if str(interaction.user.id) in id_s["p_pos"]:
							embed = discord.Embed(title="**You have already voted**", color=discord.Color.red())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							return
						if str(interaction.user.id) in id_s["p_neg"]:
							id_s["p_neg"].remove(user)
							id_s["p_pos"].append(user)

							embed = discord.Embed(title="**I changed your vote to positive for the suggestion ✅**", color=discord.Color.green())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							await asyncio.sleep(timeout_time_suggestion)
							id_m = id_s["id_m"]
							id_c = id_s["id_c"]
							id_u = id_s["id_u"]

							titolo = id_s["title"]

							pos = id_s["pos"]
							neg = id_s["neg"]

							pos_int = int(pos) + 1
							id_s["pos"] = pos_int
							pos_str = str(pos_int)

							neg_int = int(neg) - 1
							id_s["neg"] = neg_int  
							neg_str = str(neg_int)

							id_suggestion = str(id_c)
							title = str(titolo)
							user = await client.fetch_user(id_u)
							embed = discord.Embed(title=f"**Submitter:**\n`{user.name}`\n\n**Suggestion:**\n`{title}`\n\n**Suggestion votes:**\n**✅ = `{pos_str}`**\n**❌ = `{neg_str}`**", color=discord.Color.dark_gold())
							embed.set_thumbnail(url=user.avatar)
							embed.set_footer(text=f"Suggestion id: {id_suggestion}")
							await interaction.message.edit(embed=embed)
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)    
						else:
							id_s["p_pos"].append(user)
							embed = discord.Embed(title="**I upvoted the suggestion ✅**", color=discord.Color.green())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							await asyncio.sleep(timeout_time_suggestion)
							id_m = id_s["id_m"]
							id_c = id_s["id_c"]
							id_u = id_s["id_u"]
							titolo = id_s["title"]
							pos = id_s["pos"]
							neg = id_s["neg"]
							pos_int = int(pos) + 1
							id_s["pos"] = pos_int
							pos_str = str(pos_int)
							neg_str = str(neg)

							id_suggestion = str(id_c)
							title = str(titolo)
							user = await client.fetch_user(id_u)
							embed = discord.Embed(title=f"**Submitter:**\n`{user.name}`\n\n**Suggestion:**\n`{title}`\n\n**Suggestion votes:**\n**✅ = `{pos_str}`**\n**❌ = `{neg_str}`**", color=discord.Color.dark_gold())
							embed.set_thumbnail(url=user.avatar)
							embed.set_footer(text=f"Suggestion id: {id_suggestion}")
							await interaction.message.edit(embed=embed)
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)
			else:
				embed = discord.Embed(title="Error: The id of this suggestion is missing from the database\n`deleting the suggestion...`", color=discord.Color.red())
				await interaction.response.send_message(embed=embed, ephemeral=True)
				await interaction.message.delete()
				print("Error: Missing the id of the suggestion in the database")
			
		else:
			embed = discord.Embed(title="Error: The channel is not in the database\n`deleting the suggestion...`", color=discord.Color.red())
			await interaction.response.send_message(embed=embed, ephemeral=True)
			await interaction.message.delete()
			print("Error: The channel is not in the database")


	@discord.ui.button(label=None, emoji="✖️", style=discord.ButtonStyle.red, custom_id='persistant_button:suggestion_down')
	async def suggestion_down(self, interaction: discord.Interaction, button: discord.ui.Button):
		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)

		id_c = str(interaction.channel.id)
		id_m = str(interaction.message.id)
		if id_c in c_dati:
			id_c_s_n = len(c_dati[id_c]["dati"])
			id_c_s = str(c_dati[id_c])
			if id_m in id_c_s:
				for i in range(id_c_s_n):
					if id_m in c_dati[id_c]["dati"][i]["id_m"]:
						id_s = c_dati[id_c]["dati"][i]

						user = str(interaction.user.id)
						if str(interaction.user.id) in id_s["p_neg"]:
							embed = discord.Embed(title="**You have already voted**", color=discord.Color.red())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							return
						if str(interaction.user.id) in id_s["p_pos"]:
							id_s["p_pos"].remove(user)
							id_s["p_neg"].append(user)
							embed = discord.Embed(title="**I changed your vote to negative for the suggestion ❌**", color=discord.Color.red())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							await asyncio.sleep(timeout_time_suggestion)
							id_m = id_s["id_m"]
							id_c = id_s["id_c"]
							id_u = id_s["id_u"]

							titolo = id_s["title"]

							pos = id_s["pos"]
							neg = id_s["neg"]

							pos_int = int(pos) - 1
							id_s["pos"] = pos_int
							pos_str = str(pos_int)

							neg_int = int(neg) + 1
							id_s["neg"] = neg_int  
							neg_str = str(neg_int)

							id_suggestion = str(id_c)
							title = str(titolo)
							user = await client.fetch_user(id_u)
							embed = discord.Embed(title=f"**Submitter:**\n`{user.name}`\n\n**Suggestion:**\n`{title}`\n\n**Suggestion votes:**\n**✅ = `{pos_str}`**\n**❌ = `{neg_str}`**", color=discord.Color.dark_gold())
							embed.set_thumbnail(url=user.avatar)
							embed.set_footer(text=f"Suggestion id: {id_suggestion}")
							await interaction.message.edit(embed=embed)
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)    
						else:
							id_s["p_neg"].append(user)
							embed = discord.Embed(title="**I downvoted the suggestion ❌**", color=discord.Color.red())
							await interaction.response.send_message(embed=embed, ephemeral=True)
							await asyncio.sleep(timeout_time_suggestion)
							id_m = id_s["id_m"]
							id_c = id_s["id_c"]
							id_u = id_s["id_u"]

							titolo = id_s["title"]

							pos = id_s["pos"]
							neg = id_s["neg"]

							neg_int = int(neg) + 1
							id_s["neg"] = neg_int
							neg_str = str(neg_int)
							pos_str = str(pos)

							id_suggestion = str(id_c)
							title = str(titolo)
							user = await client.fetch_user(id_u)
							embed = discord.Embed(title=f"**Submitter:**\n`{user.name}`\n\n**Suggestion:**\n`{title}`\n\n**Suggestion votes:**\n**✅ = `{pos_str}`**\n**❌ = `{neg_str}`**", color=discord.Color.dark_gold())
							embed.set_thumbnail(url=user.avatar)
							embed.set_footer(text=f"Suggestion id: {id_suggestion}")
							await interaction.message.edit(embed=embed)
							with open(database_suggestion, 'w') as f:
								json.dump(c_dati, f)
			else:
				embed = discord.Embed(title="Error: The id of this suggestion is missing from the database\n`deleting the suggestion...`", color=discord.Color.red())
				await interaction.response.send_message(embed=embed, ephemeral=True)
				await interaction.message.delete()
				print("Error: Missing the id of the suggestion in the database")
		else:
			embed = discord.Embed(title="Error: The channel is not in the database\n`deleting the suggestion...`", color=discord.Color.red())
			await interaction.response.send_message(embed=embed, ephemeral=True)
			await interaction.message.delete()
			print("Error: The channel is not in the database")


@client.tree.command(name="suggestion_setup_add", description = "Add the Suggestion System to this server")
async def suggestion_setup_add(interaction: discord.Interaction, suggestion_channel:discord.TextChannel,result_channel: discord.TextChannel):
	if interaction.user.guild_permissions.manage_channels:
		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)
			
		channel_id = str(suggestion_channel.id)
		
		if channel_id in c_dati:
			embed_r = discord.Embed(title="Error: This channel has already been set up to propose suggestions/surveys", color=discord.Color.red())
			await interaction.response.send_message(embed=embed_r,ephemeral=True)
		else:
			new_data = {
				"ris_channel": f"{result_channel.id}",
				"dati": []
				}
			c_dati[channel_id] = new_data
			
			with open(database_suggestion, 'w') as f:
				json.dump(c_dati, f)
				
			embed_r = discord.Embed(title=f"**I have set up this channel: {suggestion_channel.mention} to propose suggestions/surveys and this channel: {result_channel.mention} to get the result of the suggestions/surveys**", color=discord.Color.green())
			await interaction.response.send_message(embed=embed_r,ephemeral=True)
			
			if result_channel.id == suggestion_channel.id:
				embed = discord.Embed(title="**This channel has been set up to propose suggestions/surveys and receive their results**", color=discord.Color.blurple())
				await suggestion_channel.send(embed=embed)
			else:
				embed = discord.Embed(title="**This channel has been set up to propose suggestions/surveys**", color=discord.Color.blurple())
				await suggestion_channel.send(embed=embed)
				embed_p = discord.Embed(title="**This channel has been set up to receive suggestions/surveys results**", color=discord.Color.blurple())
				await result_channel.send(embed=embed_p)
	else:
		embed = discord.Embed(title='Error: You need the permission to use this command `"manage channels"`', color=discord.Color.red())
		await interaction.response.send_message(embed=embed, ephemeral=True)



@client.tree.command(name="suggestion_setup_remove", description = "Remove the Suggestion System from this channel")
async def suggestion_setup_remove(interaction: discord.Interaction):
	if interaction.user.guild_permissions.manage_channels:

		with open(database_suggestion, 'r') as f:
			c_dati = json.load(f)
			
		channel_id = str(interaction.channel.id)
		if channel_id in c_dati:
			
			res_id = c_dati[channel_id]["ris_channel"] #res id data
			res_id_i = int(res_id)
			if channel_id == res_id_i:
				
				del c_dati[channel_id] #delete data

				with open(database_suggestion, 'w') as f:
					json.dump(c_dati, f) #load data
					
				def check_sug(msg):
					return msg.author == client.user
				await interaction.channel.purge(limit=100, check=check_sug)

				embed = discord.Embed(title="I deleted the Suggestion System from this channel", color=discord.Color.green())
				await interaction.response.send_message(embed=embed,ephemeral=True)   
			else:
				res_id_c = client.get_channel(res_id_i)
				
				del c_dati[channel_id] #delete data

				with open(database_suggestion, 'w') as f:
					json.dump(c_dati, f) #load data
					
				def check_sug(msg):
					return msg.author == client.user
				await interaction.channel.purge(limit=100, check=check_sug)

				def check_res(msg):
					return msg.author == client.user
				await res_id_c.purge(limit=100, check=check_res)


				embed = discord.Embed(title="I deleted the Suggestion System from this channel", color=discord.Color.green())
				await interaction.response.send_message(embed=embed,ephemeral=True)

		else:
			embed_r = discord.Embed(title="Error: This channel does not have a Suggestion System", color=discord.Color.red())
			await interaction.response.send_message(embed=embed_r,ephemeral=True)

	else:  
		embed = discord.Embed(title='Error: You need the permission to use this command `"manage channels"`', color=discord.Color.red())
		await interaction.response.send_message(embed=embed, ephemeral=True)



#------------Verify-------#


class CaptchaModal(ui.Modal, title='Captcha'):
	captcha_t = ui.TextInput(label='Captcha',required=True, max_length=6)

	async def on_submit(self, interaction: discord.Interaction):

		with open(database_verify, 'r') as f:
			dati = json.load(f)

		ser_id = str(interaction.guild.id)
		ro_id = int(dati[ser_id]["r_id"])

		global captcha_text
		text = captcha_text

		response_min = str(self.children[0].value)
		response = str(response_min.upper())
	
		captcha_text = None
		if response == text:
			c_embed = discord.Embed(title=" :white_check_mark: Correct CAPTCHA :white_check_mark: ", colour=discord.Color.green())
			await interaction.response.send_message(embed=c_embed, ephemeral=True)
			await asyncio.sleep(1)
			if discord.utils.get(interaction.guild.roles, id=ro_id):
				if not discord.utils.get(interaction.guild.roles, id=ro_id) in interaction.user.roles:
					role = discord.utils.get(interaction.guild.roles, id=ro_id)
					await interaction.user.add_roles(role)
				else:
					error1_embed = discord.Embed(title="Error: Unknown", color=discord.Color.red())
					error1_embed.add_field(name="Please report the bug using:", value=f"</reportbug:{slash_reportbug_id}>", inline=True)
					await interaction.edit_original_response(embed=error1_embed)
			else:
				error1_embed = discord.Embed(title="Error: Unknown", color=discord.Color.red())
				error1_embed.add_field(name="Please report the bug using:", value=f"</reportbug:{slash_reportbug_id}>", inline=True)
				await interaction.edit_original_response(embed=error1_embed)
		else:
			w_embed = discord.Embed(title=" :x: Wrong CAPTCHA :x: ", colour=discord.Color.red())
			await interaction.response.send_message(embed=w_embed, ephemeral=True)


#-------------Ui----------#


#-ReportBug

class BugModal(ui.Modal, title='Report Bug'):
	bug_name = ui.TextInput(label='Bugged Command name',required=True,placeholder='Bugged command name...', max_length=50)
	#options = [discord.SelectOption(label='Option 1', value='1'), discord.SelectOption(label='Option 2', value='2')]
	#type_of_bug = ui.Select(placeholder="Bug Type", min_values=1, max_values=1, options=options)
	answer = ui.TextInput(label='Description of the bug', style=discord.TextStyle.paragraph, max_length=300,placeholder='Bug description...')

	async def on_submit(self, interaction: discord.Interaction):
		channel = client.get_channel(reportbugchannel)
		embed = discord.Embed(title=":bug: Bug report :bug:")
		embed.add_field(name="Bugged Command name", value=self.children[0].value)
		#embed.add_field(name="Type of bug", value=self.children[1].value)
		embed.add_field(name="Description of the bug", value=self.children[1].value)
		embed.add_field(name="User:", value=f"`{interaction.user}`")
		await channel.send(embed=embed)
		embed1 = discord.Embed(title="Bug report sent", color=discord.Color.green())
		embed1.set_footer(text=footer_testo)
		await interaction.response.send_message(embed=embed1, ephemeral=True)


#------------Slash------------#


@client.tree.command(name="reportbug", description="Report a bug of a Ultimate-Bot command") #slash command
async def report_bug(interaction: discord.Interaction):
	await interaction.response.send_modal(BugModal())


#----------Admin---------------


@client.command()
@commands.guild_only()
@is_me #solo se è il mio id
async def slash_sync(ctx):
	slash = await client.tree.sync()
	#await client.tree.sync(guild=discord.Object(id=1031812528226967603))
	embed = discord.Embed(title=f"Reloading slash {len(slash)}", color=0x2c2f33)
	embed.set_footer(text=footer_testo)
	await ctx.send(embed=embed, delete_after=7)

@client.command()
@commands.guild_only()
@is_me #solo se è il mio id
async def update(ctx):
	embed = discord.Embed(title="Reloading system...", color=0x2c2f33)
	embed.set_image(url="https://support.discord.com/hc/en-us/article_attachments/206303208/eJwVyksOwiAQANC7sJfp8Ke7Lt15A0MoUpJWGmZcGe-ubl_eW7zGLmaxMZ80A6yNch-rJO4j1SJr73Uv6Wwkcz8gMae8HeXJBOjC5NEap42dokUX_4SotI8GVfBaYYDldr3n3y_jomRtD_H5ArCeI9g.zGz1JSL-9DXgpkX_SkmMDM8NWGg.gif")
	embed.add_field(name = '**System info**', value = f':gear:', inline = False)
	embed.add_field(name = ':computer: **CPU Usage**', value = f'{psutil.cpu_percent()}%', inline = False)
	embed.add_field(name = ':floppy_disk: **Memory Usage**', value = f'{psutil.virtual_memory().percent}%', inline = False)
	embed.add_field(name = ':floppy_disk: **Available Memory**', value = f'{psutil.virtual_memory().available * 100 / psutil.virtual_memory().total}%', inline = False)
	embed.add_field(name = ':globe_with_meridians: **Ping**', value = f'{round(client.latency * 1000)}ms')
	embed.set_footer(text=footer_testo)
	await ctx.send(embed=embed, delete_after=4)
	await asyncio.sleep(5)
	channel = client.get_channel(statuschannel)
	embed = discord.Embed(title=f"**Bot Maintenance🟡**", color=discord.Color.gold())
	await channel.send(embed=embed)
	exit(1)

#return await ctx.invoke(client.bot_get_command("help"), entity="commandname")


#--------Task-Loop------------#

		


#----------Error--------#

def error_log(error_title, error, info=None):
	file = open(error_log_file, "a")
	time = dt.now()
	log = f"\n\n\nError:\nTime: {time}\nTitle: \n{error_title}\nComplete Error: \n{error}\nInfo: \n{info}"
	file.write(log)
	file.close()


@client.event
async def on_command_error(ctx, error):
	if isinstance(error, discord.ext.commands.errors.CommandNotFound):
		embed = discord.Embed(title="Error: This command does not exist", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.CommandNotFound")
	elif isinstance(error, discord.ext.commands.errors.CommandInvokeError):
		await ctx.message.delete()
		embed = discord.Embed(title=f"Error: Command Invoke Error", color=discord.Color.red())
		embed.add_field(name="Please report the bug using:", value=f"</reportbug:{slash_reportbug_id}>", inline=True)
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		#embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(content = f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```")
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.CommandInvokeError")
	elif isinstance(error, discord.ext.commands.errors.MissingPermissions):
		embed = discord.Embed(title="Error: You need the permission to use this command", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.MissingPermissions")
	elif isinstance(error, discord.ext.commands.errors.MemberNotFound):
		embed = discord.Embed(title="Error: Member not found", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.MemberNotFound")
	elif isinstance(error, discord.ext.commands.errors.UserNotFound):
		embed = discord.Embed(title="Error: User not found", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.UserNotFound")
	elif isinstance(error, discord.ext.commands.errors.MissingRequiredArgument):
		embed = discord.Embed(title="Error: Missing required argument", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.MissingRequiredArgument")
	elif isinstance(error, discord.ext.commands.errors.NoPrivateMessage):
		embed = discord.Embed(title="Error: This command can only be used in servers", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		embed = discord.Embed(title=f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```", color=discord.Color.red())
		await channel.send(embed=embed)
		error_log(str(isinstance),str(error),"Error Generic: discord.ext.commands.errors.NoPrivateMessage")
	elif isinstance(error, discord.errors.HTTPException):
		embed = discord.Embed(title="Error HTTP", color=discord.Color.red())
		embed.add_field(name="Please report the bug using:", value=f"</reportbug:{slash_reportbug_id}>", inline=True)
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
		#error-chat
		channel = client.get_channel(errorchannel)
		await channel.send(content = f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```")
		error_log(str(isinstance),str(error),"Error Generic: discord.errors.HTTPException")
	elif isinstance(error, discord.NotFound):
		embed = discord.Embed(title="Error\nNot founded", color=discord.Color.red())
		embed.set_footer(text=footer_testo)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
	elif isinstance(error, commands.CommandOnCooldown):
		await asyncio.sleep(random.randint(5, 15))
		embed = discord.Embed(title="Error", color=discord.Color.red())
		embed.add_field(name=f'You cannot use this command for', value=f'**{error.retry_after:.2f} seconds**', inline=False)
		await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
	else:
		if 'not found.' in str(error):
			embed = discord.Embed(title="Error: Not found", color=discord.Color.red())
			embed.set_footer(text=footer_testo)
			await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
			#error-chat
			channel = client.get_channel(errorchannel)
			await channel.send(content = f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```")
			error_log(str(isinstance),str(error),"Error Generic: not found.")    
		else:
			embed = discord.Embed(title="Error: Unknown", color=discord.Color.red())
			embed.add_field(name="Please report the bug using:", value=f"</reportbug:{slash_reportbug_id}>", inline=True)
			embed.set_footer(text=footer_testo)
			await ctx.send(embed=embed, delete_after=generic_error_delete_after_time)
			#error-chat
			channel = client.get_channel(errorchannel)
			await channel.send(content = f"**[Errore]** \nisinstance: ```{isinstance}```\nerror: ```{str(error)}```")
			error_log(str(isinstance),str(error),"Error Generic: Unknown")
			raise error
		
	  

client.run(token_json)
