import discord
from discord.ext import commands
from discord import app_commands
import json
import os
import random
import asyncio
from flask import Flask
from threading import Thread

# ==========================================
# שרת אינטרנט לשמירה על הבוט באוויר ב-Render
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "הבוט עידו | מפעיל מחובר ופעיל!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# ==========================================
# הגדרות הבוט - עידו | מפעיל
# ==========================================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

class IdoBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        try:
            synced = await self.tree.sync()
            print(f"סונכרנו {len(synced)} פקודות סלאש בהצלחה!")
        except Exception as e:
            print(f"שגיאה בסנכרון פקודות סלאש: {e}")

bot = IdoBot()
POINTS_FILE = "points.json"

def load_points():
    if os.path.exists(POINTS_FILE):
        with open(POINTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_points(data):
    with open(POINTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@bot.event
async def on_ready():
    print(f"✅ הבוט {bot.user} (עידו | מפעיל) מחובר ומוכן לפעולה!")

# ==========================================
# פקודת סלאש: /say
# ==========================================
@bot.tree.command(name="say", description="שליחת הודעה בשם הבוט לערוץ")
@app_commands.describe(הודעה="מה תרצה שהבוט יכתוב?")
@app_commands.checks.has_permissions(manage_messages=True)
async def say_command(interaction: discord.Interaction, הודעה: str):
    await interaction.channel.send(הודעה)
    await interaction.response.send_message("✅ ההודעה נשלחה לערוץ!", ephemeral=True)

# ==========================================
# פקודת סלאש: /הגרלה
# ==========================================
class GiveawayView(discord.ui.View):
    def __init__(self, timeout_seconds):
        super().__init__(timeout=timeout_seconds)
        self.participants = set()

    @discord.ui.button(label="השתתף בהגרלה 🎉", style=discord.ButtonStyle.success)
    async def join_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id in self.participants:
            await interaction.response.send_message("כבר נרשמת להגרלה הזו!", ephemeral=True)
        else:
            self.participants.add(interaction.user.id)
            await interaction.response.send_message("נרשמת להגרלה בהצלחה! בהצלחה 🍀", ephemeral=True)

@bot.tree.command(name="הגרלה", description="יצירת הגרלה חדשה בשרת")
@app_commands.describe(פרס="מה הפרס בהגרלה?", דקות="כמה דקות ההגרלה תימשך?")
@app_commands.checks.has_permissions(manage_messages=True)
async def giveaway(interaction: discord.Interaction, פרס: str, דקות: int):
    seconds = דקות * 60
    view = GiveawayView(timeout_seconds=seconds)
    
    embed = discord.Embed(
        title="🎉 הגרלה חדשה! 🎉",
        description=f"**הפרס:** {פרס}\n**משך ההגרלה:** {דקות} דקות\n\nלחצו על הכפתור למטה כדי להשתתף!",
        color=discord.Color.gold()
    )
    embed.set_footer(text="עידו | מפעיל")
    
    await interaction.response.send_message(embed=embed, view=view)
    message = await interaction.original_response()
    
    await asyncio.sleep(seconds)
    
    view.stop()
    if len(view.participants) == 0:
        end_embed = discord.Embed(
            title="🎉 ההגרלה הסתיימה! 🎉",
            description=f"**הפרס:** {פרס}\nאף אחד לא השתתף בהגרלה 😢",
            color=discord.Color.red()
        )
    else:
        winner_id = random.choice(list(view.participants))
        winner = interaction.guild.get_member(winner_id)
        winner_mention = winner.mention if winner else f"<@{winner_id}>"
        end_embed = discord.Embed(
            title="🎉 ההגרלה הסתיימה! 🎉",
            description=f"**הפרס:** {פרס}\n**הזוכה המאושר/ת:** {winner_mention} 🥳",
            color=discord.Color.green()
        )
    
    end_embed.set_footer(text="עידו | מפעיל")
    await message.edit(embed=end_embed, view=None)

# ==========================================
# פקודות קידומת (!)
# ==========================================

@bot.command(name="נקודה")
@commands.has_permissions(manage_messages=True)
async def add_point(ctx, member: discord.Member):
    data = load_points()
    user_id = str(member.id)
    data[user_id] = data.get(user_id, 0) + 1
    save_points(data)
    await ctx.send(f"✅ נוספה נקודה ל-{member.mention}! סך הכל יש לו/לה כעת **{data[user_id]}** נקודות.")

@bot.command(name="הסרנקודה")
@commands.has_permissions(manage_messages=True)
async def remove_point(ctx, member: discord.Member):
    data = load_points()
    user_id = str(member.id)
    current = data.get(user_id, 0)
    if current > 0:
        data[user_id] = current - 1
        save_points(data)
        await ctx.send(f"❌ הוסרה נקודה מ-{member.mention}. נותרו לו/לה כעת **{data[user_id]}** נקודות.")
    else:
        await ctx.send(f"ל-{member.mention} כבר יש 0 נקודות, לא ניתן להוריד עוד.")

@bot.command(name="מצבנקודות")
async def leaderboard(ctx):
    data = load_points()
    if not data:
        await ctx.send("עדיין לא נצברו נקודות בשרת!")
        return

    sorted_users = sorted(data.items(), key=lambda x: x[1], reverse=True)
    
    embed = discord.Embed(title="🏆 טבלת מצב נקודות - עידו | מפעיל", color=discord.Color.blue())
    description = ""
    
    for index, (user_id, points) in enumerate(sorted_users[:15], start=1):
        if points > 0:
            member = ctx.guild.get_member(int(user_id))
            name = member.display_name if member else f"משתמש ({user_id})"
            description += f"**{index}.** {name} — **{points}** נקודות\n"
            
    if not description:
        description = "אין כרגע משתמשים עם נקודות."
        
    embed.description = description
    await ctx.send(embed=embed)

@bot.command(name="עד")
async def random_until(ctx, max_num: int):
    if max_num < 1:
        await ctx.send("אנא הזן מספר חיובי הגדול מ-0.")
        return
    chosen = random.randint(1, max_num)
    await ctx.send(f"🎲 המספר שיצא בין 1 ל-{max_num} הוא: **{chosen}**")

# הפעלת השרת והבוט
keep_alive()
token = os.environ.get("TOKEN")
if token:
    try:
        bot.run(token)
    except Exception as e:
        print(f"❌ שגיאה בהתחברות לדיסקורד (בדוק את הטוקן או את ה-Intents): {e}")
else:
    print("❌ שגיאה: לא נמצא משתנה סביבה בשם TOKEN ב-Render!")
