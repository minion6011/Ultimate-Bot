import discord
from discord import app_commands, ui
from discord.ext import commands

import asyncio, json

from config import Config as config
from database import Database

class Ticket(commands.Cog,
        name="Ticket",
        description = "Commands used to set up/remove a ticket system",
        group_extras = {
            "emoji": "🎫",
            "color": discord.Color.gold()
        }
    ):
    def __init__(self, client: commands.Bot) -> None:
        self.client = client

    async def cog_load(self) -> None:
        self.client.add_view(self.OpenTicketView())
        self.client.add_view(self.CloseTicketBtn())


    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        Database.Ticket.removeServer(guild)


    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        if not isinstance(channel, discord.TextChannel): # Not necessary
            return
        Database.Ticket.removeChannel(channel.id)


    class TicketModal(ui.Modal, title='Ticket Setup'):
        a = ui.TextInput(
            label = 'Message Title',
            required = True,
            placeholder = 'Message title...',
            max_length = 50
        )
        b = ui.TextInput(
            label = 'Message Description',
            required = True, 
            style = discord.TextStyle.paragraph,
            max_length = 300,
            placeholder = 'Message Description...'
        )
        c = ui.TextInput(
            label = 'Ticket Button Text',
            required = True,
            placeholder = 'Button Text...',
            max_length = 50
        )
        async def on_submit(self, interaction: discord.Interaction):
            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            title = self.children[0]
            description = self.children[1]
            text = self.children[2]

            if not isinstance(title, discord.TextInput) or not isinstance(description, discord.TextInput) or not isinstance(text, discord.TextInput):
                raise app_commands.errors.CheckFailure("Invalid UI Input")
                

            response = Database.Ticket.registerChannel(interaction.channel.id)

            if not response:
                embed = discord.Embed(
                    title = "Unable to setup the ticket system in this channel",
                    description = "It's suggested to try to remove the ticket system",
                    color = discord.Color.red()
                )

                await interaction.response.send_message(embed=embed, ephemeral=True)
                return

            embed = discord.Embed(
                title = 'The ticket system has been set up',
                color = discord.Color.green()
            )

            await interaction.response.send_message(embed=embed, ephemeral=True)

            embed = discord.Embed(
                title = title.value,
                description = description.value,
                color = discord.Color.green()
            )

            view = discord.ui.View(timeout=None)
            view.add_item(
                Ticket.OpenTicketBtn(
                    str(text.value)
                )
            )

            await interaction.channel.send(embed=embed, view=view)
            
    class OpenTicketView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)
            self.add_item(Ticket.OpenTicketBtn(label=None))

    class OpenTicketBtn(discord.ui.Button):
        def __init__(self, label):
            super().__init__(
                label = label,
                emoji = "✉️",
                style = discord.ButtonStyle.green,
                custom_id = "persistant_button:ticket_open"
            )

        async def callback(self, interaction: discord.Interaction): # Warning may need to send the response message earlier
            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            if interaction.guild is None:
                raise app_commands.NoPrivateMessage()

            if not isinstance(interaction.user, discord.Member):
                raise app_commands.NoPrivateMessage()
            
            check = Database.Ticket.checkChannel(interaction.channel.id)
            if not check:
                embed = discord.Embed(
                    title = 'This channel has not been set to initiate tickets',
                    color = discord.Color.red()
                )

                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            tN = Database.Ticket.nextTicketNumber()

            ticketName = f'ticket-{tN}'
            ticketChannel = await interaction.guild.create_text_channel(name=ticketName)

            await ticketChannel.set_permissions(
                target=interaction.guild.default_role,
                send_messages=False, read_messages=False
            )
            await ticketChannel.set_permissions(
                interaction.user, 
                attach_files=True, send_messages=True, read_messages=True, read_message_history=True, add_reactions=True
            )
            for role in interaction.guild.roles:
                if role.permissions.moderate_members:
                    await ticketChannel.set_permissions(
                        role,
                        attach_files=True, send_messages=True, read_messages=True, read_message_history=True, add_reactions=True
                    )

            embed = discord.Embed(
                title = f'`{interaction.user.name}` - Ticket n.`{tN}`',
                color = discord.Color.blue()
            )
            
            await ticketChannel.send(embed=embed, view=Ticket.CloseTicketBtn())
            
            embed = discord.Embed(
                title = 'The ticket was opened.',
                color = discord.Color.green()
            )

            await interaction.response.send_message(embed=embed, ephemeral=True)


    class CloseTicketBtn(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.button(label='Close Ticket', emoji="🔒", style=discord.ButtonStyle.red, custom_id='persistant_button:ticket_close')
        async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
            if not isinstance(interaction.user, discord.Member):
                raise app_commands.errors.NoPrivateMessage()
            
            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            if not interaction.user.guild_permissions.moderate_members:
                raise app_commands.errors.MissingPermissions(missing_permissions=["moderate members"])

            if not 'ticket-' in str(interaction.channel.name):
                raise app_commands.errors.CheckFailure("This channel is not a ticket.")

            
            embed = discord.Embed(
                title = 'The ticket will be closed in `5` seconds...',
                color = discord.Color.dark_blue()
            )

            await interaction.response.send_message(embed=embed, ephemeral=True)

            await asyncio.sleep(5)
            await interaction.channel.delete()


    class TicketBtn(discord.ui.View):
        def __init__(self):
            super().__init__()
            self.value = None

        @discord.ui.button(label="Add", emoji="➕", style=discord.ButtonStyle.green)
        async def Ticket_add(self, interaction: discord.Interaction, button: discord.ui.Button):
            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            response = Database.Ticket.checkChannel(interaction.channel.id)

            if response:
                embed = discord.Embed(
                    title = 'The ticket system has already been set up in this channel.', 
                    color = discord.Color.red()
                )

                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            await interaction.response.send_modal(Ticket.TicketModal())


        @discord.ui.button(label="Remove",emoji="➖", style=discord.ButtonStyle.red)
        async def Ticket_remove(self, interaction: discord.Interaction, button: discord.ui.Button):
            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            response = Database.Ticket.removeChannel(interaction.channel.id)

            if not response:
                embed = discord.Embed(
                    title = 'The ticket system has not been set up in this channel.',
                    color = discord.Color.red()
                )

                await interaction.response.send_message(embed=embed, ephemeral=True)
                return

            embed = discord.Embed(
                title = 'The ticket system as been removed.',
                color=discord.Color.red()
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)

            def check(msg):
                return msg.author == interaction.client.user

            if not isinstance(interaction.channel, discord.TextChannel):
                raise app_commands.errors.CheckFailure("This action only works in text channels.")

            await interaction.channel.purge(limit=20, check=check)
            

    @app_commands.command(
        name="ticket",
        description = "Set up the ticket system on the server"
    )
    @app_commands.checks.has_permissions(moderate_members=True)
    @app_commands.guild_only()
    async def ticket(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title = "`🎫` Ticket System Setup",
            description = "Select the option you want to execute:",
            color = discord.Color.yellow()
        )
        embed.add_field(
            name = "`🟢` Add Ticket System",
            value = "Press the **green button** to add the ticket system to this channel.",
            inline = True
        )
        embed.add_field(
            name="`🔴` Remove Ticket System", 
            value="Press the **red button** to remove the ticket system from this channel.",
            inline=True
        )

        await interaction.response.send_message(embed=embed, ephemeral=True, view=Ticket.TicketBtn())

async def setup(client: commands.Bot) -> None:
    await client.add_cog(Ticket(client))