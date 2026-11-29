import discord
from discord.ext import commands
from datetime import datetime
import random
import os
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler

class PingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"TWINS Bot is alive!")

def run_web():
    port = int(os.environ.get("PORT", 8080))
    HTTPServer(("0.0.0.0", port), PingHandler).serve_forever()

Thread(target=run_web, daemon=True).start()
# Токен подтянется автоматически из настроек хостинга (Environment Variables)
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True
intents.voice_states = True

GAMES_CONFIG = [
    {"id": "cs2", "label": "CS2", "emoji": "🔫", "role_name": "🔫 CS2", "color": 0xE0E0E0, "cat_name": "╔══ ◈ CS2 ◈ ══╗"},
    {"id": "dota2", "label": "Dota 2", "emoji": "⚔️", "role_name": "⚔️ Dota 2", "color": 0xC0C0C0, "cat_name": "╔══ ◈ DOTA 2 ◈ ══╗"},
    {"id": "rust", "label": "Rust", "emoji": "☢️", "role_name": "☢️ Rust", "color": 0xA9A9A9, "cat_name": "╔══ ◈ RUST ◈ ══╗"},
    {"id": "valorant", "label": "VALORANT", "emoji": "🎯", "role_name": "🎯 VALORANT", "color": 0x808080, "cat_name": "╔══ ◈ VALORANT ◈ ══╗"},
]

class GameRoleButton(discord.ui.Button):
    def __init__(self, game_cfg):
        super().__init__(
            label=game_cfg["label"],
            emoji=game_cfg["emoji"],
            style=discord.ButtonStyle.secondary,
            custom_id=f"twins_role_{game_cfg['id']}"
        )
        self.role_name = game_cfg["role_name"]

    async def callback(self, interaction: discord.Interaction):
        role = discord.utils.get(interaction.guild.roles, name=self.role_name)
        if not role:
            await interaction.response.send_message(f"❌ Роль **{self.role_name}** не найдена.", ephemeral=True)
            return

        if role in interaction.user.roles:
            await interaction.user.remove_roles(role)
            await interaction.response.send_message(f"➖ Роль **{self.role_name}** снята.", ephemeral=True)
        else:
            await interaction.user.add_roles(role)
            await interaction.response.send_message(f"➕ Роль **{self.role_name}** выдана!", ephemeral=True)

class GameRolesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        for game in GAMES_CONFIG:
            self.add_item(GameRoleButton(game))

class TwinsBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(GameRolesView())

bot = TwinsBot()

def get_log_channel(guild):
    return discord.utils.get(guild.text_channels, name="📋・логи")

def in_bot_channel():
    async def predicate(ctx):
        bot_ch = discord.utils.get(ctx.guild.text_channels, name="🤖・команды-ботов")
        if bot_ch and ctx.channel != bot_ch:
            await ctx.send(f"🤖 Используй игровые команды в канале {bot_ch.mention}, чтобы не засорять чат!", delete_after=6)
            try:
                await ctx.message.delete(delay=6)
            except discord.Forbidden:
                pass
            return False
        return True
    return commands.check(predicate)

@bot.event
async def on_ready():
    print(f"Бот {bot.user} успешно запущен в облаке! Все системы TWINS активны.")

# ================= ПЛАШКА-ИНСТРУКЦИЯ ДЛЯ КАНАЛА БОТОВ =================

@bot.command()
@commands.has_permissions(administrator=True)
async def bot_info(ctx):
    guild = ctx.guild
    bot_ch = discord.utils.get(guild.text_channels, name="🤖・команды-ботов")
    if not bot_ch:
        await ctx.send("❌ Канал `🤖・команды-ботов` не найден.")
        return

    embed = discord.Embed(
        title="◈ ПЕСОЧНИЦА БОТОВ TWINS ◈",
        description=(
            "Этот канал создан для взаимодействия с **TWINS Helper** и другими ботами сервера, "
            "чтобы не засорять основной чат.\n\n"
            "**Доступные команды:**"
        ),
        color=0xFFFFFF
    )
    embed.add_field(name="🌕 `!coin` — Монета Судьбы", value="Подбрасывает монету (**Свет** или **Тень**).", inline=False)
    embed.add_field(name="🎲 `!roll [число]` — Бросок кубика", value="Выдаёт случайное число от `1` до `100` (или до указанного числа).", inline=False)
    embed.add_field(name="🔮 `!8ball [вопрос]` — Оракул TWINS", value="Предсказывает исход любого события.", inline=False)
    embed.add_field(name="⚔️ `!duel @игрок` — Дуэль в Зазеркалье", value="Вызывает участника на дуэль и определяет победителя.", inline=False)
    embed.add_field(name="🖤 `!ship @игрок1 @игрок2` — Совместимость", value="Проверяет уровень синхронизации между двумя участниками.", inline=False)
    embed.add_field(name="📌 Правило канала", value="Все игровые команды работают **только здесь**.", inline=False)
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.set_footer(text="TWINS Helper • Используй !help_twins для быстрого вызова списка")

    msg = await bot_ch.send(embed=embed)
    try:
        await msg.pin()
    except discord.Forbidden:
        pass

    if ctx.channel != bot_ch:
        await ctx.send(f"✅ Плашка опубликована и закреплена в {bot_ch.mention}!", delete_after=8)

# ================= МИНИ-ИГРЫ ДЛЯ КАНАЛА БОТОВ =================

@bot.command()
@in_bot_channel()
async def help_twins(ctx):
    embed = discord.Embed(
        title="🤖 БЫСТРАЯ СПРАВКА ПО КОМАНДАМ",
        description=(
            "`!coin` — подбросить монету\n"
            "`!roll [число]` — случайное число\n"
            "`!8ball [вопрос]` — вопрос Оракулу\n"
            "`!duel @игрок` — дуэль с участником\n"
            "`!ship @игрок1 @игрок2` — проверка совместимости"
        ),
        color=0xD3D3D3
    )
    await ctx.send(embed=embed)

@bot.command()
@in_bot_channel()
async def coin(ctx):
    side = random.choice(["🌕 **СВЕТ** (Орёл)", "🌑 **ТЕНЬ** (Решка)"])
    embed = discord.Embed(description=f"{ctx.author.mention} подбросил монету... Выпало: {side}", color=0xD3D3D3)
    await ctx.send(embed=embed)

@bot.command()
@in_bot_channel()
async def roll(ctx, max_num: int = 100):
    if max_num < 2:
        max_num = 100
    result = random.randint(1, max_num)
    await ctx.send(f"🎲 {ctx.author.mention} выбросил **{result}** (из {max_num})")

@bot.command(name="8ball")
@in_bot_channel()
async def magic_ball(ctx, *, question: str = None):
    if not question:
        await ctx.send("❓ Напиши вопрос после команды, например: `!8ball мы выиграем катку?`")
        return
    answers = [
        "Безусловно, так и будет.", "Звёзды Зазеркалья говорят — да.", "Шансы высоки.",
        "Туман скрывает ответ, спроси позже.", "Не рассчитывай на это.", "Тени шепчут — нет.",
        "Однозначно нет.", "Всё зависит только от тебя."
    ]
    embed = discord.Embed(title="🔮 Оракул TWINS", color=0xA9A9A9)
    embed.add_field(name="Вопрос", value=question, inline=False)
    embed.add_field(name="Ответ", value=f"**{random.choice(answers)}**", inline=False)
    await ctx.send(embed=embed)

@bot.command()
@in_bot_channel()
async def duel(ctx, opponent: discord.Member = None):
    if not opponent or opponent == ctx.author or opponent.bot:
        await ctx.send("⚔️ Упомяни реального участника сервера: `!duel @ник`")
        return
    winner = random.choice([ctx.author, opponent])
    loser = opponent if winner == ctx.author else ctx.author
    phrases = [
        f"⚔️ В схватке теней **{winner.display_name}** перехитрил **{loser.display_name}** и одержал победу!",
        f"🔫 Быстрый выстрел — и **{winner.display_name}** оставляет **{loser.display_name}** позади!",
        f"🌑 Зазеркалье выбрало победителя: **{winner.display_name}** одолел **{loser.display_name}**."
    ]
    embed = discord.Embed(title="◈ ДУЭЛЬ В ЗАЗЕРКАЛЬЕ ◈", description=random.choice(phrases), color=0xFFFFFF)
    await ctx.send(embed=embed)

@bot.command()
@in_bot_channel()
async def ship(ctx, user1: discord.Member = None, user2: discord.Member = None):
    if not user1:
        await ctx.send("🖤 Укажи одного или двух участников: `!ship @ник1 @ник2`")
        return
    if not user2:
        user2 = ctx.author
    percent = random.randint(0, 100)
    bar = "█" * (percent // 10) + "░" * (10 - percent // 10)
    embed = discord.Embed(
        title="◈ СОВМЕСТИМОСТЬ ОТРАЖЕНИЙ ◈",
        description=f"**{user1.display_name}** + **{user2.display_name}** = **{percent}%**\n`[{bar}]`",
        color=0x808080
    )
    await ctx.send(embed=embed)

# ================= МОДУЛЬ ЛОГИРОВАНИЯ =================

@bot.event
async def on_member_join(member):
    role = discord.utils.get(member.guild.roles, name="✧ Отражение [Участник]")
    if role:
        try:
            await member.add_roles(role)
        except discord.Forbidden:
            print("Нет прав для выдачи роли!")
    log_ch = get_log_channel(member.guild)
    if not log_ch:
        return
    embed = discord.Embed(title="📥 Участник присоединился", description=f"{member.mention} (`{member}`)", color=0xFFFFFF, timestamp=datetime.now())
    embed.add_field(name="Аккаунт создан", value=member.created_at.strftime("%d.%m.%Y %H:%M"), inline=True)
    embed.add_field(name="Всего участников", value=str(member.guild.member_count), inline=True)
    if member.display_avatar:
        embed.set_thumbnail(url=member.display_avatar.url)
    await log_ch.send(embed=embed)

@bot.event
async def on_member_remove(member):
    log_ch = get_log_channel(member.guild)
    if not log_ch:
        return
    embed = discord.Embed(title="📤 Участник покинул сервер", description=f"**{member}** (`ID: {member.id}`)", color=0x2F3136, timestamp=datetime.now())
    if member.display_avatar:
        embed.set_thumbnail(url=member.display_avatar.url)
    await log_ch.send(embed=embed)

@bot.event
async def on_message_delete(message):
    if message.author.bot or not message.guild:
        return
    log_ch = get_log_channel(message.guild)
    if not log_ch or message.channel == log_ch:
        return
    content = message.content if message.content else "*[Медиафайл или вложение без текста]*"
    embed = discord.Embed(title="🗑 Сообщение удалено", description=f"**Автор:** {message.author.mention}\n**Канал:** {message.channel.mention}", color=0x808080, timestamp=datetime.now())
    embed.add_field(name="Содержимое", value=content[:1024], inline=False)
    await log_ch.send(embed=embed)

@bot.event
async def on_message_edit(before, after):
    if before.author.bot or not before.guild or before.content == after.content:
        return
    log_ch = get_log_channel(before.guild)
    if not log_ch or before.channel == log_ch:
        return
    embed = discord.Embed(title="✏️ Сообщение изменено", description=f"**Автор:** {before.author.mention}\n**Канал:** {before.channel.mention} ([Перейти]({after.jump_url}))", color=0xA9A9A9, timestamp=datetime.now())
    embed.add_field(name="Было", value=before.content[:1024] or "*[пусто]*", inline=False)
    embed.add_field(name="Стало", value=after.content[:1024] or "*[пусто]*", inline=False)
    await log_ch.send(embed=embed)

@bot.event
async def on_voice_state_update(member, before, after):
    if member.bot:
        return
    log_ch = get_log_channel(member.guild)
    if not log_ch:
        return
    embed = None
    if before.channel is None and after.channel is not None:
        embed = discord.Embed(title="🔊 Вход в голосовой канал", description=f"{member.mention} зашёл в **{after.channel.name}**", color=0xD3D3D3, timestamp=datetime.now())
    elif before.channel is not None and after.channel is None:
        embed = discord.Embed(title="🔇 Выход из голосового канала", description=f"{member.mention} вышел из **{before.channel.name}**", color=0x4F4F4F, timestamp=datetime.now())
    elif before.channel != after.channel:
        embed = discord.Embed(title="🔀 Переход между каналами", description=f"{member.mention} перешёл из **{before.channel.name}** в **{after.channel.name}**", color=0xA9A9A9, timestamp=datetime.now())
    if embed:
        await log_ch.send(embed=embed)

bot.run(TOKEN)
