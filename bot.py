import discord
from discord.ext import commands
from datetime import datetime
import json

intents = discord.Intents.default()
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "voice_times.json"

try:
    with open(DATA_FILE, "r") as f:
        voice_data = json.load(f)
except FileNotFoundError:
    voice_data = {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(voice_data, f, indent=4)

@bot.event
async def on_ready():
    print(f"{bot.user} 온라인!")

@bot.event
async def on_voice_state_update(member, before, after):
    user_id = str(member.id)

    if before.channel is None and after.channel is not None:
        if user_id not in voice_data:
            voice_data[user_id] = {"total_seconds": 0, "last_join": None}
        voice_data[user_id]["last_join"] = datetime.utcnow().isoformat()
        save_data()

    elif before.channel is not None and after.channel is None:
        if user_id in voice_data and voice_data[user_id]["last_join"]:
            join = datetime.fromisoformat(voice_data[user_id]["last_join"])
            delta = datetime.utcnow() - join
            voice_data[user_id]["total_seconds"] += int(delta.total_seconds())
            voice_data[user_id]["last_join"] = None
            save_data()

@bot.command()
async def voice_time(ctx, member: discord.Member = None):
    member = member or ctx.author
    user_id = str(member.id)

    if user_id not in voice_data:
        await ctx.send("기록 없음")
        return

    total = voice_data[user_id]["total_seconds"]

    if voice_data[user_id]["last_join"]:
        join = datetime.fromisoformat(voice_data[user_id]["last_join"])
        total += int((datetime.utcnow() - join).total_seconds())

    h, r = divmod(total, 3600)
    m, s = divmod(r, 60)

    await ctx.send(f"{member.display_name}: {h}시간 {m}분 {s}초")

bot.run(MTUxMDk1MDI1NjE0ODM1MzA4NA.Gj5Fw3.buo3gZPaH_F_cciQoFY3RqcgRyw71tPDsDtMaQ)
