import discord
from discord import app_commands
from discord.ext import commands

import asyncio, yt_dlp


YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "auto",
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}


class Music(commands.Cog,
		name="Music",
		description="Commands used to play music in voice channels",
		group_extras = {
			"emoji": "🎵",
			"color": discord.Color.purple()
		}
	):
	def __init__(self, client: commands.Bot) -> None:
		self.client = client


	@commands.Cog.listener()
	async def on_voice_state_update(self, member, before, after) -> None:
		voice_client = member.guild.voice_client

		if member.display_name == self.client.user:
			if voice_client.is_playing():
				voice_client.stop()


	async def extract_track_info(self, query: str) -> dict:
		loop = asyncio.get_running_loop()

		def _extract():
			with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl: # pyright: ignore[reportArgumentType]
				info = ydl.extract_info(query, download=False)
				if info is None:
					raise ValueError("No information found for the track.")

				if "entries" in info and info["entries"]:
					first_entry = next(iter(info["entries"]), None)
					if first_entry is not None:
						info = first_entry

				return {
					"title": info.get("title", "Unknown title"),
					"url": info.get("url"),
					"duration": info.get("duration"), # seconds
					"uploader": info.get("uploader") or info.get("channel") or "N/A",
					"thumbnail": info.get("thumbnail"),
				}

		return await loop.run_in_executor(None, _extract)


	@app_commands.command(
		name='play',
		description='Plays a song'
	)
	@app_commands.guild_only()
	async def play(self, interaction: discord.Interaction, query: str):
		if interaction.guild is None:
			raise app_commands.errors.CheckFailure("This command can only be used inside a server.")

		if not isinstance(interaction.user, discord.Member):
			raise app_commands.errors.NoPrivateMessage()
		
		if interaction.user.voice is None or interaction.user.voice.channel is None:
			raise discord.app_commands.errors.CheckFailure("The user needs to be connected to a voice channel.")

		vc = interaction.guild.voice_client

		if vc is not None and not isinstance(vc, discord.VoiceClient):
			raise app_commands.errors.CheckFailure("The bot as an invalid voice client")
		
		if vc is not None and vc.is_playing():
			raise discord.app_commands.errors.CheckFailure("Unable to play the requested song because another song is already playing.")
	
		if "playlist?list=" in query:
			raise discord.app_commands.errors.CheckFailure("Playlists are not supported") # May cause problem cause it needs to use .edit_original_response


		embed = discord.Embed(
			title = ":arrows_clockwise: Downloading song :musical_note:",
			color = discord.Colour.blue()
		)

		await interaction.response.send_message(embed=embed, ephemeral=True)


		if query.startswith("https://youtu.be/"):
			query = query.replace("https://youtu.be/", "https://youtube.com/watch?v=")

		is_url = query.startswith("https://")

		target = query if is_url else f"ytsearch1:{query}"

		track = await self.extract_track_info(target)

		channel = interaction.user.voice.channel
		vc = interaction.guild.voice_client

		if not channel:
			raise app_commands.errors.CheckFailure("The user is in an invalid voice channel")

		if vc is None:
			vc = await channel.connect()
		if isinstance(vc, discord.VoiceClient) and vc.channel != channel:
			await vc.move_to(channel)

		if not isinstance(vc, discord.VoiceClient):
			raise app_commands.errors.CheckFailure("The bot as an invalid voice client")

		source = discord.PCMVolumeTransformer(
			discord.FFmpegPCMAudio(
				track["url"],
				before_options=FFMPEG_OPTIONS["before_options"],
				options=FFMPEG_OPTIONS["options"],
			),
			volume=0.5,
		)

		vc.play(source)

		minutes, seconds = divmod(track["duration"], 60)
	
		embed = discord.Embed(
			description = f"## {track['title']}\n\n`{track['uploader']}` \n\n`{minutes}:{seconds}` :clock10:\n**⇆  ◁◁ㅤ❚❚ㅤ▷▷ㅤ ↻**",
			color = discord.Colour.red()
		)
		embed.set_image(url=track["thumbnail"])

		await interaction.edit_original_response(embed=embed)
	
		while vc.is_playing() or vc.is_paused():
			await asyncio.sleep(1)
		
		await vc.disconnect()
	
		embed = discord.Embed(title="***:cd: The song is ended***", color=discord.Colour.dark_blue())
		await interaction.edit_original_response(embed=embed)


	@app_commands.command(
		name="stop",
		description="Stop a song",
	)
	@app_commands.guild_only()
	async def stop(self, interaction: discord.Interaction) -> None:
		if interaction.guild is None:
			raise app_commands.errors.CheckFailure("This command can only be used inside a server.")

		if not isinstance(interaction.user, discord.Member):
			raise app_commands.errors.NoPrivateMessage()

		voice_client = interaction.guild.voice_client
		user_channel = interaction.user.voice.channel if interaction.user.voice else None

		if voice_client is not None and not isinstance(voice_client, discord.VoiceClient):
			raise app_commands.errors.CheckFailure("The bot as an invalid voice client")

		if not voice_client or not voice_client.is_connected():
			raise app_commands.errors.CheckFailure("The bot is not connected to a voice channel.")

		if user_channel is None or user_channel != voice_client.channel:
			raise app_commands.errors.CheckFailure("You need to be in the same voice channel as the bot to stop the song.")

		was_playing = voice_client.is_playing() or voice_client.is_paused()

		if voice_client.is_playing() or voice_client.is_paused():
			voice_client.stop()

		await voice_client.disconnect()

		embed = discord.Embed(
			title=":cd: The song has been stopped" if was_playing else ":x: The bot has been disconnected",
			color=discord.Colour.red(),
		)
		await interaction.response.send_message(embed=embed, ephemeral=True)


	@app_commands.command(
		name="volume",
		description="Set the volume of the song",
	)
	@app_commands.guild_only()
	async def volume(self, interaction: discord.Interaction, volume: float) -> None:
		if interaction.guild is None:
			raise app_commands.errors.CheckFailure("This command can only be used inside a server.")

		if not isinstance(interaction.user, discord.Member):
			raise app_commands.errors.NoPrivateMessage()


		voice_client = interaction.guild.voice_client
		user_channel = interaction.user.voice.channel if interaction.user.voice else None

		if voice_client is not None and not isinstance(voice_client, discord.VoiceClient):
			raise app_commands.errors.CheckFailure("The bot as an invalid voice client")

		if not voice_client or not voice_client.is_connected():
			raise app_commands.errors.CheckFailure("Please enter the voice chat where the bot is.")

		if user_channel is None or user_channel != voice_client.channel:
			raise app_commands.errors.CheckFailure("Please enter the voice chat where the bot is.")

		if not (voice_client.is_playing() or voice_client.is_paused()) or voice_client.source is None:
			raise app_commands.errors.CheckFailure("No songs playing at the moment.")

		if volume < 0.0 or volume > 10.0:
			raise discord.app_commands.errors.CheckFailure("The max of volume is `10.0`, the min is `0.0`.")

		if not isinstance(voice_client.source, discord.PCMVolumeTransformer):
			raise discord.app_commands.errors.CheckFailure("Volume control is not supported on this audio source.")

		voice_client.source.volume = volume
		embed = discord.Embed(
			title=f":loud_sound: Volume set to `{volume}`.",
			color=discord.Colour.blue(),
		)
		await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(client: commands.Bot) -> None:
	await client.add_cog(Music(client))