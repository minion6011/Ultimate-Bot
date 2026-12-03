import discord
from discord import app_commands
from discord.ext import commands

class Template(commands.Cog,
        name="Template",
        description="Template cog",
        group_extras = {
            "emoji": "🔰",
            "color": discord.Color.green()
        }
    ):
    def __init__(self, client: commands.Bot) -> None:
        self.client = client
    
    
    @commands.Cog.listener()
    async def on_ready(self) -> None:
        print("Template ready event")


    @commands.command(
        name="template",
        description="Template description",
        usage="N/A"
    )
    #@commands.guild_only()
    #@commands.has_permissions(administrator=True)
    #@commands.cooldown(1, 10, commands.BucketType.user)
    async def template_command(self, ctx):
        #do stuff...
        return


    @app_commands.command(
        name='template',
        description='Template desc'
    )
    @app_commands.guild_only()
    #@app_commands.checks.has_permissions(administrator=True)
    async def template_slash(self, interaction: discord.Interaction):
        #do stuff...
        await interaction.response.send_message(content="response", ephemeral=True)

async def setup(client: commands.Bot) -> None:
    await client.add_cog(Template(client))