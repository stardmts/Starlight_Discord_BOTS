##Imports
import datetime
import os
import discord
import discord.ui
from dotenv import load_dotenv

##Setup
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

TAG_LIST = ["<@533971497681682433>"]

KEYWORDS = ["Website", "discord", "emails", "order", "fail", "phone", "iternet", "wifi", "log", "password", "unable", "streaming", "logged", "account", "elliot", "product", "working"]

ticketing_channel_id = 1577044577641037854

##Bot_Functionality
@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if not message.guild:
        return

    if message.channel.id == 1577044577641037854:
        return

    if (any(tag in message.content for tag in TAG_LIST)) or (any(kword in message.content.lower() for kword in KEYWORDS)):

        embed = discord.Embed(title="IT-TICKET", description=f"Incoming IT issue, Original message is: {message.content}", colour=discord.Color.pink(),timestamp=datetime.datetime.now(datetime.timezone.utc))
        embed.set_author(name=message.author.display_name,icon_url=message.author.display_avatar.url)
        
        for attachment in message.attachments:
            if attachment.content_type and attachment.content_type.startswith("image/"):
                embed.set_image(url=attachment.url)

        ticketing_channel = client.get_channel(ticketing_channel_id) or await client.fetch_channel(ticketing_channel_id)

        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="Go to message", url=message.jump_url))

        await ticketing_channel.send(embed=embed, view=view)

client.run(TOKEN)