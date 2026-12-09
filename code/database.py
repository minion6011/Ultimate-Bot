from config import Config
import json, discord, datetime


class Database:

	database_ticket = Config.DB.TicketDB
	database_giveaway = Config.DB.GiveawayDB
	database_verify = Config.DB.VerifyDB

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
			with open(Database.database_verify, "r") as f:
				data = json.load(f)
			
			if not Database.Verify.checkGuild(guild_id):
				return False

			guild_id_str = str(guild_id)

			del data[guild_id_str]

			with open(Database.database_verify, 'w') as f:
				json.dump(data, f)

			return True
		

		@staticmethod
		def add(guild_id: int, channel_id: int, role_id: int) -> bool:
			with open(Database.database_verify, 'r') as f:
				data = json.load(f)

			if Database.Verify.checkGuild(guild_id):
				return False
			
			guild_id_str = str(guild_id)

			data[guild_id_str] = {
				"channel_id": channel_id,
				"role_id": role_id
			}
			
			with open(Database.database_verify, 'w') as f:
				json.dump(data, f)

			return True


		@staticmethod
		def checkGuild(guild_id: int) -> bool:
			with open(Database.database_verify, 'r') as f:
				data = json.load(f)

			guild_id_str = str(guild_id)

			if guild_id_str in data:
				return True
			
			return False
		

		@staticmethod
		def getData(guild_id: int) -> dict:
			with open(Database.database_verify, 'r') as f:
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

			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)

			cr_tmp = datetime.datetime.now().timestamp()

			for id in data:
				tms = data[id]["tms"]
				if cr_tmp + tollerance > tms:
					ids.append(int(id))

			return ids


		@staticmethod
		def getAllIds() -> list[int]:
			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)
			
			ids = []

			for id in data:
				ids.append(int(id))

			return ids


		@staticmethod
		def register(timestamp: int | float, prize: str, channel_id: int, message_id: int) -> None:
			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)

			id = str(message_id)
			data[id] = {
				"channel_id": channel_id,
				"tms": timestamp,
				"prize": prize,
				"participants": []
			}            
			
			with open(Database.database_giveaway, 'w') as f:
				json.dump(data, f)

			return
		

		@staticmethod
		def remove(message_id: int) -> None:
			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)

			id = str(message_id)
			del data[id]
			
			with open(Database.database_giveaway, 'w') as f:
				json.dump(data, f)

			return


		@staticmethod
		def getData(message_id: int) -> dict:
			with open(Database.database_giveaway, 'r') as f:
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
			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)

			participants = data[str(message_id)]["participants"]

			if member_id in participants:
				return False

			participants.append(member_id)
			
			with open(Database.database_giveaway, 'w') as f:
				json.dump(data, f)

			return True
		

		@staticmethod
		def removeMember(message_id: int, member_id: int) -> bool:
			with open(Database.database_giveaway, 'r') as f:
				data = json.load(f)

			participants = data[str(message_id)]["participants"]

			if not member_id in participants:
				return False

			participants.remove(member_id)
			
			with open(Database.database_giveaway, 'w') as f:
				json.dump(data, f)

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
			
			with open(Database.database_ticket, 'r') as f:
				data = json.load(f)

			if not "channels" in data:
				data["channels"] = []
			if not "nT" in data:
				data["nT"] = 0

			with open(Database.database_ticket, 'w') as f:
				json.dump(data, f)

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

			with open(Database.database_ticket, 'r') as f:
				data = json.load(f)

			if not id in data["channels"]:
				return False

			data["channels"].remove(id)
			
			with open(Database.database_ticket, 'w') as f:
				json.dump(data, f)

			return True


		@staticmethod
		def registerChannel(id: int) -> bool:
			"""
			Registers a ticket channel in the DB.
			Returns a boolean value indicating whether the action was successful
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r') as f:
				data = json.load(f)
			channels = data["channels"]

			if id in channels:
				return False

			data["channels"].append(id)
			
			with open(Database.database_ticket, 'w') as f:
				json.dump(data, f)

			return True


		@staticmethod
		def checkChannel(id: int) -> bool:
			"""
			Checks if a channel is in the DB
			Returns a boolean value indicating whether the search was successful
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r') as f:
				data = json.load(f)

			channels = data["channels"]

			return id in channels


		@staticmethod
		def nextTicketNumber() -> int:
			"""
			Returns the new ticket number, and increments the number in the DB
			"""
			Database.Ticket._lazyCheck()

			with open(Database.database_ticket, 'r') as f:
				data = json.load(f)

			data["nT"] += 1

			with open(Database.database_ticket, 'w') as f:
				json.dump(data, f)
			
			return data["nT"]