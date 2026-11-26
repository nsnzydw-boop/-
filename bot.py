
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


class ActivityModal(discord.ui.Modal, title="יצירת פעילות חדשה"):
    activity_name = discord.ui.TextInput(
        label="שם הפעילות",
        placeholder="לדוגמה: חידון טריוויה"
    )

    activity_description = discord.ui.TextInput(
        label="תיאור הפעילות",
        style=discord.TextStyle.paragraph,
        placeholder="כתבו כאן את פרטי הפעילות..."
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"🎉 {self.activity_name.value}",
            description=self.activity_description.value,
            color=discord.Color.gold()
        )
        embed.set_footer(text="מערכת ההפעלות")

        await interaction.channel.send(embed=embed)
        await interaction.response.send_message(
            "הפעילות פורסמה בהצלחה! 🎉",
            ephemeral=True
        )


class ActivityPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="יצירת פעילות",
        emoji="🎉",
        style=discord.ButtonStyle.success
    )
    async def create_activity(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        if not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message(
                "אין לך הרשאה להשתמש בכפתור הזה.",
                ephemeral=True
            )
            return

        await interaction.response.send_modal(ActivityModal())


@bot.tree.command(
    name="פאנלהפעלות",
    description="פתיחת פאנל ניהול ההפעלות"
)
@app_commands.checks.has_permissions(manage_guild=True)
async def activity_panel(interaction: discord.Interaction):

    embed = discord.Embed(
        title="🎉 פאנל ניהול ההפעלות",
        description=(
            "ברוכים הבאים למערכת ניהול ההפעלות!\n\n"
            "באמצעות הפאנל תוכלו ליצור פעילויות חדשות "
            "ולפרסם אותן בשרת."
        ),
        color=discord.Color.gold()
    )

    await interaction.response.send_message(
        embed=embed,
        view=ActivityPanel()
    )


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot is ready: {bot.user}")


bot.run("YOUR_BOT_TOKEN")
