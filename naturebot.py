import discord
from discord.ext import commands
import asyncio
import os
from flask import Flask
from threading import Thread

TOKEN = os.getenv("TOKEN")
HELP_CHANNEL_ID = int(os.getenv("HELP_CHANNEL_ID", "123456789012345678"))

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

class HelpView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def create_ticket(self, interaction: discord.Interaction, category: str, emoji: str):
        guild = interaction.guild
        user = interaction.user
        channel_name = f"{category}-{user.name.lower()}"
        existing = discord.utils.get(guild.text_channels, name=channel_name)
        if existing:
            await interaction.response.send_message(f"Your ticket is already open: {existing.mention}", ephemeral=True)
            return
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        channel = await guild.create_text_channel(name=channel_name, overwrites=overwrites, topic=f"{category} ticket for {user.name} | Nature3D")
        await channel.send(f"{emoji} {user.mention} Welcome to **{category}** Support!\n\nPlease explain your problem here, staff will reply soon!\nTo close this ticket type `!close`")
        await interaction.response.send_message(f"Your ticket has been created: {channel.mention}", ephemeral=True)

    @discord.ui.button(label="Blender_Help", style=discord.ButtonStyle.secondary, custom_id="blender_help", emoji="➕", row=0)
    async def blender_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "blender-help", "🧡")
    @discord.ui.button(label="Unreal_Engine_Help", style=discord.ButtonStyle.secondary, custom_id="unreal_help", emoji="➕", row=0)
    async def unreal_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "unreal-help", "🔵")
    @discord.ui.button(label="General", style=discord.ButtonStyle.secondary, custom_id="general_help", emoji="➕", row=0)
    async def general_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "general-help", "💬")
    @discord.ui.button(label="Stuff_Help", style=discord.ButtonStyle.secondary, custom_id="stuff_help", emoji="➕", row=0)
    async def stuff_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "stuff-help", "🟣")

@bot.event
async def on_ready():
    print(f"Bot is Online: {bot.user} ✅")
    bot.add_view(HelpView())

@bot.command()
async def ping(ctx):
    await ctx.send("Pong! Bot is working! 🏓")

@bot.command()
async def setup_help(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Only Admin can use this command!")
        return
    embed = discord.Embed(
        title="❓ Do you want HELP?",
        description="**Need help with Nature3D?**\n\nIf you want help then select category which help you want\n\nStaff Is online for help choose category for help\n\n**Click a category below to open a ticket!**",
        color=0x2B2D31
    )
    embed.set_footer(text="Nature3D • Support Center")
    channel = bot.get_channel(HELP_CHANNEL_ID)
    if channel is None:
        channel = ctx.channel
    await channel.send(embed=embed, view=HelpView())
    await ctx.send("✅ Help message sent!")

@bot.command()
async def close(ctx):
    if "-help-" in ctx.channel.name or ctx.channel.name.startswith("help-"):
        await ctx.send("Ticket will close in 5 seconds... 👋")
        await asyncio.sleep(5)
        await ctx.channel.delete(reason="Ticket closed")
    else:
        await ctx.send("This command only works in ticket channels!")

# --- KEEP ALIVE FOR RENDER WEB SERVICE ---
app = Flask('')
@app.route('/')
def home():
    return "Nature3D Bot is Online!"

def run():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

Thread(target=run).start()

bot.run(TOKEN)
