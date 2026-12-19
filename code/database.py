from config import Config
import json, discord, datetime
from typing import Literal

"""
The database is still 'unsuitable' for the production environment, but it was put together quickly and crudely to meet deadlines.

It will need to be redone.
"""


class Database:

	database_ticket = Config.DB.TicketDB
	database_giveaway = Config.DB.GiveawayDB
	database_verify = Config.DB.VerifyDB
	database_suggestion = Config.DB.SuggestionDB

	class Suggestion:
		"""
		json Struct
		{
			"suggestion_channel_id": {
				"result_channel": <int>,
				"suggestions": {
					"message.id": {
						"title": <str>,
						"creator_id": <int>,
						"votes": {
							"positive": [<member.id>],
							"negative": [<member.id>]
						}
					}
				}
			}
		}
		"""
		@staticmethod
		def _load_data() -> dict:
			with open(Database.database_suggestion, 'r', encoding='utf-8') as f:
				return json.load(f)
		

		@staticmethod
		def _save_data(data: dict) -> None:
			with open(Database.database_suggestion, "w", encoding="utf-8") as f:
				json.dump(data, f, indent=4, ensure_ascii=False)


		@staticmethod
		def checkSuggestion(suggestion_channel: discord.TextChannel, suggestion_message: discord.Message | discord.PartialMessage) -> bool:
			data = Database.Suggestion._load_data()

			suggestion_channel_id = str(suggestion_channel.id)
			suggestion_id = str(suggestion_message.id)

			if suggestion_channel_id in data:
				if suggestion_id in data[suggestion_channel_id]["suggestions"]:
					return True

			return False
		
		@staticmethod
		def checkSuggestionByIds(suggestion_channel_id: int, suggestion_id: int) -> bool:
			data = Database.Suggestion._load_data()

			if suggestion_channel_id in data:
				if suggestion_id in data[suggestion_channel_id]["suggestions"]:
					return True

			return False
		

		@staticmethod
		def checkChannel(suggestion_channel: discord.TextChannel) -> bool:
			data = Database.Suggestion._load_data()

			suggestion_channel_id = str(suggestion_channel.id)

			if suggestion_channel_id in data:
				return True

			return False


		@staticmethod
		def add(suggestion_channel: discord.TextChannel, result_channel: discord.TextChannel) -> bool:
			if Database.Suggestion.checkChannel(suggestion_channel):
				return False

			data = Database.Suggestion._load_data()


			suggestion_channel_id = str(suggestion_channel.id)
			result_channel_id = result_channel.id

			data[suggestion_channel_id] = {
				"result_channel": result_channel_id,
				"suggestions": {}
			}            
			
			Database.Suggestion._save_data(data)

			return True


		@staticmethod
		def addSuggestion(
			suggestion_channel: discord.TextChannel,
			creator: discord.Member,
			message: discord.Message,
			title: str
		) -> bool:
			data = Database.Suggestion._load_data()

			if not Database.Suggestion.checkChannel(suggestion_channel):
				return False

			suggestion_channel_id = str(suggestion_channel.id)

			suggestion_id = str(message.id)

			suggestions = data[suggestion_channel_id]["suggestions"]
			
			suggestions[suggestion_id] = {
				"title": title,
				"creator_id": creator.id,
				"votes": {
					"positive": [],
					"negative": []
				}
			}

			Database.Suggestion._save_data(data)

			return True


		@staticmethod
		def addVote(
			suggestion_channel: discord.TextChannel,
			message: discord.Message,
			action: Literal["positive", "negative"],
			member: discord.Member
		) -> dict:
			data = Database.Suggestion._load_data()

			if not Database.Suggestion.checkSuggestion(suggestion_channel, message):
				raise ValueError("The suggestion doesn't exist inside the Database, it probably belongs to the previous suggestion system, it is recommended to delete the message")
			
			suggestion_channel_id = str(suggestion_channel.id)
			message_id = str(message.id)

			suggestion = data[suggestion_channel_id]["suggestions"][message_id]

			if suggestion["creator_id"] == member.id:
				raise Exception("You can't vote if you are the creator of the suggestion")

			votes = suggestion["votes"]
			action_votes = votes[action]

			if member.id in action_votes:
				raise Exception("You cannot vote twice")
			
			for vote in votes:
				if vote == action:
					continue
				if member.id in votes[vote]:
					votes[vote].remove(member.id)
			
			action_votes.append(member.id)

			Database.Suggestion._save_data(data)

			return suggestion["votes"]
		

		@staticmethod
		def removeSuggestionByMessage(message: discord.Message | discord.PartialMessage) -> None:
			data = Database.Suggestion._load_data()

			if not isinstance(message.channel, discord.TextChannel):
				return

			status = Database.Suggestion.checkSuggestion(message.channel, message)

			if not status:
				return

			channel_id = str(message.channel.id)
			message_id = str(message.id)
			
			del data[channel_id]["suggestions"][message_id]
		
			Database.Suggestion._save_data(data)


		@staticmethod
		def remove(suggestion_channel: discord.TextChannel) -> bool:
			if not Database.Suggestion.checkChannel(suggestion_channel):
				return False
			
			data = Database.Suggestion._load_data()

			id = str(suggestion_channel.id)

			channel = data[id]
			del channel["suggestions"]

			Database.Suggestion._save_data(data)

			return True

		@staticmethod
		def getChannelSuggestionIds(channel: discord.TextChannel) -> list[tuple]:
			ls = []
			
			status = Database.Suggestion.checkChannel(channel)

			if not status:
				return ls
			
			data = Database.Suggestion._load_data()
			channel_id = str(channel.id)

			suggestions = data[channel_id]["suggestions"]
			for suggestion in suggestions:
				ls.append(
					(
						suggestion,
						suggestions[suggestion]["title"]
					)
				)

			return ls


		@staticmethod
		def getResult(suggestion_channel: discord.TextChannel) -> int:
			if not Database.Suggestion.checkChannel(suggestion_channel):
				raise ValueError("Invalid suggestion channel")
			
			data = Database.Suggestion._load_data()

			channel_id = str(suggestion_channel.id)

			return data[channel_id]["result_channel"]

			

	class Verify:
		"""
		json Struct
		{
			"guild_id": {
				"channel_id": <int>,
				"role_id": <int>
			}
		}
		"""


		@staticmethod
		def removeServer(guild_id: int) -> bool:
			with open(Database.database_verify, 'r', encoding='utf-8') as f:
				data = json.load(f)
			
			if not Database.Verify.checkGuild(guild_id):
				return False

			guild_id_str = str(guild_id)

			del data[guild_id_str]

			with open(Database.database_verify, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True
		

		@staticmethod
		def add(guild_id: int, channel_id: int, role_id: int) -> bool:
			with open(Database.database_verify, 'r', encoding='utf-8') as f:
				data = json.load(f)

			if Database.Verify.checkGuild(guild_id):
				return False
			
			guild_id_str = str(guild_id)

			data[guild_id_str] = {
				"channel_id": channel_id,
				"role_id": role_id
			}
			
			with open(Database.database_verify, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True


		@staticmethod
		def checkGuild(guild_id: int) -> bool:
			with open(Database.database_verify, 'r', encoding='utf-8') as f:
				data = json.load(f)

			guild_id_str = str(guild_id)

			if guild_id_str in data:
				return True
			
			return False
		

		@staticmethod
		def getData(guild_id: int) -> dict:
			with open(Database.database_verify, 'r', encoding='utf-8') as f:
				data = json.load(f)

			if not Database.Verify.checkGuild(guild_id):
				raise ValueError("No data found with the provided guild id")
			
			guild_id_str = str(guild_id)

			return data[guild_id_str]
		

		@staticmethod
		def getRoleId(guild_id: int) -> int:
			data = Database.Verify.getData(guild_id)

			role_id = int(data["role_id"])
			return role_id
		

		@staticmethod
		def getChannelId(guild_id: int) -> int:
			data = Database.Verify.getData(guild_id)

			channel_id = int(data["channel_id"])
			return channel_id

	class Giveaway:
		"""
		json Struct
		{
			"msg_id": {
				"channel_id": <int>,
				"tms": <int | float>,
				"prize": <str>,
				"participants": [<member.id>]
			}
		}
		"""


		@staticmethod
		def checkTime(tollerance: int | float) -> list[int]:
			"""
			Note: The tollarance is expressed in seconds
			"""
			ids = []

			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			cr_tmp = datetime.datetime.now().timestamp()

			for id in data:
				tms = data[id]["tms"]
				if cr_tmp + tollerance > tms:
					ids.append(int(id))

			return ids


		@staticmethod
		def getAllIds() -> list[int]:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)
			
			ids = []

			for id in data:
				ids.append(int(id))

			return ids


		@staticmethod
		def register(timestamp: int | float, prize: str, channel_id: int, message_id: int) -> None:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			id = str(message_id)
			data[id] = {
				"channel_id": channel_id,
				"tms": timestamp,
				"prize": prize,
				"participants": []
			}            
			
			with open(Database.database_giveaway, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return
		

		@staticmethod
		def remove(message_id: int) -> None:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			id = str(message_id)
			del data[id]
			
			with open(Database.database_giveaway, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return


		@staticmethod
		def getData(message_id: int) -> dict:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			msg_id = str(message_id)

			if not msg_id in data:
				raise ValueError("No data found with the provided message id")

			return data[msg_id]
		

		@staticmethod
		def getTimestamp(message_id: int) -> int:
			data = Database.Giveaway.getData(message_id)

			tms = int(data["tms"])
			return tms
		

		@staticmethod
		def addMember(message_id: int, member_id: int) -> bool:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			participants = data[str(message_id)]["participants"]

			if member_id in participants:
				return False

			participants.append(member_id)
			
			with open(Database.database_giveaway, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True
		

		@staticmethod
		def removeMember(message_id: int, member_id: int) -> bool:
			with open(Database.database_giveaway, 'r', encoding='utf-8') as f:
				data = json.load(f)

			participants = data[str(message_id)]["participants"]

			if not member_id in participants:
				return False

			participants.remove(member_id)
			
			with open(Database.database_giveaway, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True

	class Ticket:
		"""
		json Struct:
		{
			"tN": <int>,
			"channels": [<channel.id>]
		}
		"""
		_lazyChecked = False


		@classmethod
		def _lazyCheck(cls) -> None:
			if cls._lazyChecked: # One check x runtime
				return
			
			with open(Database.database_ticket, 'r', encoding='utf-8') as f:
				data = json.load(f)

			if not "channels" in data:
				data["channels"] = []
			if not "nT" in data:
				data["nT"] = 0

			with open(Database.database_ticket, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			cls._lazyChecked = True


		@staticmethod
		def removeServer(server: discord.Guild) -> None:
			"""
			Tries to remove a server from the DB by checking if one of his channels is in the DB.
			"""
			for channel in server.text_channels:
				Database.Ticket.removeChannel(channel.id)
				

		@staticmethod
		def removeChannel(id: int) -> bool:
			"""
			Removes a ticket channel from the DB.
			Returns a boolean value indicating whether the action was successful
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r', encoding='utf-8') as f:
				data = json.load(f)

			if not id in data["channels"]:
				return False

			data["channels"].remove(id)
			
			with open(Database.database_ticket, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True


		@staticmethod
		def registerChannel(id: int) -> bool:
			"""
			Registers a ticket channel in the DB.
			Returns a boolean value indicating whether the action was successful
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r', encoding='utf-8') as f:
				data = json.load(f)
			channels = data["channels"]

			if id in channels:
				return False

			data["channels"].append(id)
			
			with open(Database.database_ticket, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)

			return True


		@staticmethod
		def checkChannel(id: int) -> bool:
			"""
			Checks if a channel is in the DB
			Returns a boolean value indicating whether the search was successful
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r', encoding='utf-8') as f:
				data = json.load(f)

			channels = data["channels"]

			return id in channels


		@staticmethod
		def nextTicketNumber() -> int:
			"""
			Returns the new ticket number, and increments the number in the DB
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r', encoding='utf-8') as f:
				data = json.load(f)

			data["nT"] += 1

			with open(Database.database_ticket, 'w', encoding='utf-8') as f:
				json.dump(data, f, indent=4, ensure_ascii=False)
			
			return data["nT"]