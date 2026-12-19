import discord
from discord.ext import commands

from config import Config as config

class BaseView(discord.ui.View):
    async def on_error(
        self,
        interaction: discord.Interaction,
        error: Exception,
        item: discord.ui.Item,
    ) -> None:
        await manage_error(interaction, error)


async def manage_error(target: commands.Context | discord.Interaction, error: Exception) -> None:
    real_error = getattr(error, "original", error)
    error_name = type(real_error).__name__
    error_text = str(real_error) or "No additional details"

    print(f"Error: {error_name}: {error_text}")

    embed = discord.Embed(
        title=error_name[:256],
        description=error_text[:4096],
        color=discord.Color.red(),
    )

    try:
        if isinstance(target, commands.Context):
            await target.send(embed=embed, delete_after=config.EDT)
        elif isinstance(target, discord.Interaction):
            if target.response.is_done():
                await target.followup.send(embed=embed, ephemeral=True)
            else:
                await target.response.send_message(embed=embed, ephemeral=True)
    except discord.HTTPException as e:
        print(f"Unable to send the embed: {e}")


async def message_exists(channel: discord.TextChannel, message: discord.PartialMessage) -> bool:
    try:
        await message.fetch()
        return True
    except discord.NotFound:
        return False
    except discord.Forbidden:
        raise
    except discord.HTTPException:
        raise