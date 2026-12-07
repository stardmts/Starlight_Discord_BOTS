##Imports
import datetime
import json
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from datetime import date

##Setup
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
BACKUP_FILE = "calendar_backup.txt"

def save_calendar(data: dict[str, date]) -> None:
    serializable = {name: d.isoformat() for name, d in data.items()}
    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=4)

def load_calendar() -> dict[str, date]:
    with open(BACKUP_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
        return {name: date.fromisoformat(d_str) for name, d_str in raw_data.items()}


class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
    
    async def setup_hook(self):
        await self.tree.sync()

bot = MyBot()

calendar = load_calendar()

##Bot_Functionality
##Commands
@bot.tree.command(name="help", description="View a list of all commands")
async def help(interaction: discord.Interaction):
    help_msg = (
        "**HELP:**\n\n"
        "`@Calendar` - To view the whole calendar\n\n"
        "**Commands**\n"
        "• `/calendar` - Another way to view the whole calendar\n"
        "• `/search SHOW_NAME` - To get the date of a specific show\n"
        "• `/add SHOW_NAME SHOW_DATE` - To add a show to the calendar, Show date must be DD/MM/YYYY\n"
        "• `/remove SHOW_NAME` - To remove a show from the calendar\n"
        "• `/update_name SHOW_NAME NEW_NAME` - To remove a show from the calendar\n"
        "• `/update_date SHOW_NAME NEW_NAME` - To remove a show from the calendar\n"
        "• `/help` - View this message\n"
    )
    embed = discord.Embed(title="Help", description=help_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="calendar", description="View full calendar")
async def calendar_display(interaction: discord.Interaction):
    embed = discord.Embed(title="Calendar:", colour=discord.Color.random())
    sorted_calendar = sorted(calendar.items(), key=lambda item: item[1])
    lines = []
    for name, d in sorted_calendar:
        formatted_date = d.strftime("%d %b %Y")
        lines.append(f"• **{name}** — {formatted_date}")
    embed.description = "\n".join(lines)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="search", description="Search the calendar")
async def search(interaction: discord.Interaction, show: str):
    if show.lower() in calendar:
        search_msg = (f"{show}: {calendar[show.lower()]}")
    else:
        search_msg = ("Show not found")
    embed = discord.Embed(title="Calendar Search", description=search_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="add", description="Add to calendar")
async def add(interaction: discord.Interaction, show :str, show_date: str):
    if show.lower() in calendar:
        add_msg = (f"Show {show} already exists")
    else:
        try:
            parsed_date = datetime.datetime.strptime(show_date, "%d/%m/%Y").date()
            calendar[show.lower()] = parsed_date
            add_msg = (f"Show {show} added")
            save_calendar(calendar)
        except ValueError:
            add_msg = "Invalid date format. Please use DD/MM/YYYY"
    embed = discord.Embed(title="Show add", description=add_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="remove", description="Remove from calendar")
async def remove(interaction: discord.Interaction, show: str):
    if show.lower() in calendar:
        removed_show = calendar.pop(show.lower(), None)
        if removed_show is not None:
            remove_msg = (f"Show {show} removed")
            save_calendar(calendar)
        else:
            remove_msg = (f"Show {show} unsuccessfuly removed")
    else:
        remove_msg = (f"Show {show} not found")
    embed = discord.Embed(title="Show remove", description=remove_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="update_name", description="Update show's name")
async def update_name(interaction: discord.Interaction, show: str, new_show_name: str):
    if show.lower() in calendar:
        calendar[new_show_name.lower()] = calendar.pop[show.lower()]
        update_name_msg = (f"Show {show} renamed to {new_show_name}")
        save_calendar(calendar)
    else:
        update_name_msg = (f"Show {show} unsuccessfuly removed")
    embed = discord.Embed(title="Show name update", description=update_name_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="update_date", description="Update show's date")
async def update_date(interaction: discord.Interaction, show: str, new_date: str):
    parsed_date = datetime.datetime.strptime(new_date, "%d/%m/%Y").date()
    if show.lower() in calendar:
        calendar[show.lower] = parsed_date
        update_date_msg = (f"Show {show} date updated to {parsed_date}")
        save_calendar(calendar)
    else:
        update_date_msg = (f"Show {show} unsuccessfuly updated")
    embed = discord.Embed(title="Show date update", description=update_date_msg, colour=discord.Color.random())
    await interaction.response.send_message(embed=embed)

##view whole calendar
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if bot.user in message.mentions:
        embed = discord.Embed(title="Calendar:", colour=discord.Color.random())
        sorted_calendar = sorted(calendar.items(), key=lambda item: item[1])
        lines = []
        for name, d in sorted_calendar:
            formatted_date = d.strftime("%d %b %Y")
            lines.append(f"• **{name}** — {formatted_date}")
        embed.description = "\n".join(lines)
        await message.reply(embed=embed)

bot.run(TOKEN)