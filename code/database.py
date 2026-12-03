from config import Config
import json, discord


class Database:

    database_ticket = Config.DB.TicketDB

    class Ticket:
        """
        Json Struct:
        {
            "tN": <int>
            "channels": [<channelid>]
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
        def removeServer(server: discord.Guild):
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