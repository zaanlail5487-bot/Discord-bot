import os
import datetime
import random
from typing import Optional
from threading import Thread
from flask import Flask
import discord
from discord import app_commands
from discord.ext import commands

# ==================== Render 防休眠假網頁伺服器 ====================
app = Flask('')

@app.route('/')
def home():
    return "Discord Bot 正在運行中！"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# ==================== 機器人基本設定 ====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True 

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f'成功登入為 {bot.user.name} ({bot.user.id})')
    try:
        synced = await bot.tree.sync()
        print(f"成功同步了 {len(synced)} 個斜線指令")
    except Exception as e:
        print(f"同步指令時發生錯誤: {e}")

# ==================== 基礎與數學指令 ====================

@bot.tree.command(name="哈囉", description="跟機器人打招呼")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"哈囉，{interaction.user.mention}！", ephemeral=True)

@bot.tree.command(name="說話", description="讓機器人幫你說話")
@app_commands.describe(text="你想讓機器人說的話")
async def say(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(f"{interaction.user.name} 說：{text}")

@bot.tree.command(name="數學加法", description="計算兩個數字相加")
@app_commands.describe(num1="第一個數字", num2="第二個數字")
async def add(interaction: discord.Interaction, num1: int, num2: int):
    result = num1 + num2
    await interaction.response.send_message(f"計算結果：`{num1} + {num2} = {result}`", ephemeral=True)

@bot.tree.command(name="數學減法", description="計算兩個數字相減 (第一個數字減第二個數字)")
@app_commands.describe(num1="被減數 (被扣的數字)", num2="減數 (要扣掉的數字)")
async def subtract(interaction: discord.Interaction, num1: int, num2: int):
    result = num1 - num2
    await interaction.response.send_message(f"計算結果：`{num1} - {num2} = {result}`", ephemeral=True)

@bot.tree.command(name="數學乘法", description="計算兩個數字相乘")
@app_commands.describe(num1="第一個數字", num2="第二個數字")
async def multiply(interaction: discord.Interaction, num1: float, num2: float):
    result = num1 * num2
    await interaction.response.send_message(f"計算結果：`{num1:g} × {num2:g} = {result:g}`", ephemeral=True)

@bot.tree.command(name="數學除法", description="計算兩個數字相除")
@app_commands.describe(num1="分子 (被除數)", num2="分母 (除數，不能為 0)")
async def divide(interaction: discord.Interaction, num1: float, num2: float):
    if num2 == 0:
        await interaction.response.send_message("❌ 錯誤：分母不能為 0！")
        return
    result = num1 / num2
    await interaction.response.send_message(f"計算結果：`{num1:g} ÷ {num2:g} = {result:g}`", ephemeral=True)

# ==================== 頻道與成員管理指令 ====================

@bot.tree.command(name="clear", description="批次刪除頻道中的訊息 (僅限管理員)")
@app_commands.describe(amount="要刪除的訊息數量 (預設為 5 則，最大 100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int = 5):
    if amount < 1 or amount > 100:
        await interaction.response.send_message("❌ 錯誤：一次只能刪除 1 到 100 則訊息！", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 成功清除了 `{len(deleted)}` 則訊息！", ephemeral=True)

@bot.tree.command(name="kick", description="將指定成員踢出伺服器 (僅限管理員)")
@app_commands.describe(member="要踢出的成員", reason="剔除原因 (選填)")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "未提供原因"):
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該成員的權限比機器人高，我無法踢出他！", ephemeral=True)
        return
    await member.kick(reason=reason)
    await interaction.response.send_message(f"👞 **{member.name}** 已被踢出伺服器。\n原因：`{reason}`")

@bot.tree.command(name="ban", description="將指定成員永久封鎖 (僅限管理員)")
@app_commands.describe(member="要封鎖的成員", reason="封鎖原因 (選填)")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "未提供原因"):
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該成員的權限比機器人高，我無法封鎖他！", ephemeral=True)
        return
    await member.ban(reason=reason)
    await interaction.response.send_message(f"🔨 **{member.name}** 已被永久封鎖。\n原因：`{reason}`")

@bot.tree.command(name="mute", description="將指定成員禁言/逾時 (僅限管理員)")
@app_commands.describe(member="要禁言的成員", minutes="禁言時間 (單位：分鐘，預設 10 分鐘)", reason="禁言原因 (選填)")
@app_commands.checks.has_permissions(moderate_members=True)
async def mute(interaction: discord.Interaction, member: discord.Member, minutes: int = 10, reason: str = "未提供原因"):
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該成員的權限比機器人高，我無法禁言他！", ephemeral=True)
        return
    duration = datetime.timedelta(minutes=minutes)
    await member.timeout(duration, reason=reason)
    await interaction.response.send_message(f"🤫 **{member.name}** 已被禁言 `{minutes}` 分鐘。\n原因：`{reason}`")

@bot.tree.command(name="unmute", description="解除指定成員的禁言狀態 (僅限管理員)")
@app_commands.describe(member="要解除禁言的成員", reason="解除原因 (選填)")
@app_commands.checks.has_permissions(moderate_members=True)
async def unmute(interaction: discord.Interaction, member: discord.Member, reason: str = "未提供原因"):
    if not member.is_timed_out():
        await interaction.response.send_message(f"❓ **{member.name}** 目前並沒有處於禁言狀態。", ephemeral=True)
        return
    await member.timeout(None, reason=reason)
    await interaction.response.send_message(f"🔊 已恢復 **{member.name}** 的發言權限。\n原因：`{reason}`")

# ==================== A. 伺服器進階維護 ====================

@bot.tree.command(name="slowmode", description="設定當前頻道的慢速冷卻時間 (僅限管理員)")
@app_commands.describe(seconds="冷卻秒數 (設定為 0 則關閉，最高 21600 秒)")
@app_commands.checks.has_permissions(manage_channels=True)
async def slowmode(interaction: discord.Interaction, seconds: int):
    if seconds < 0 or seconds > 21600:
        await interaction.response.send_message("❌ 錯誤：秒數必須介於 0 到 21600 之間！", ephemeral=True)
        return
    await interaction.channel.edit(slowmode_delay=seconds)
    if seconds == 0:
        await interaction.response.send_message("🔓 已關閉當前頻道的慢速模式。")
    else:
        await interaction.response.send_message(f"⏳ 已開啟慢速模式！成員現在每 `{seconds}` 秒只能發送一條訊息。")

@bot.tree.command(name="lockdown", description="鎖定當前頻道，禁止一般成員發言 (僅限管理員)")
@app_commands.checks.has_permissions(manage_roles=True)
async def lockdown(interaction: discord.Interaction):
    everyone = interaction.guild.default_role
    await interaction.channel.set_permissions(everyone, send_messages=False)
    await interaction.response.send_message("🔒 **此頻道已被管理員緊急鎖定！** 所有人暫時無法在此發言。")

@bot.tree.command(name="unlock", description="解除當前頻道的鎖定狀態 (僅限管理員)")
@app_commands.checks.has_permissions(manage_roles=True)
async def unlock(interaction: discord.Interaction):
    everyone = interaction.guild.default_role
    await interaction.channel.set_permissions(everyone, send_messages=None)
    await interaction.response.send_message("🔓 **頻道已解除鎖定！** 恢復正常聊天秩序。")

@bot.tree.command(name="rename_channel", description="快速修改當前頻道的名稱 (僅限管理員)")
@app_commands.describe(new_name="新的頻道名稱")
@app_commands.checks.has_permissions(manage_channels=True)
async def rename_channel(interaction: discord.Interaction, new_name: str):
    old_name = interaction.channel.name
    await interaction.channel.edit(name=new_name)
    await interaction.response.send_message(f"📝 頻道名稱已由 `#{old_name}` 修改為 `#{new_name}`。", ephemeral=True)

@bot.tree.command(name="nickname", description="修改指定成員在伺服器內的暱稱 (僅限管理員)")
@app_commands.describe(member="目標成員", new_nickname="新暱稱 (留空則恢復預設名字)")
@app_commands.checks.has_permissions(manage_nicknames=True)
async def nickname(interaction: discord.Interaction, member: discord.Member, new_nickname: Optional[str] = None):
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該成員的權限比機器人高，我無法修改他的暱稱！", ephemeral=True)
        return
    await member.edit(nick=new_nickname)
    name_display = new_nickname if new_nickname else member.name
    await interaction.response.send_message(f"🏷️ 已將 **{member.name}** 的暱稱修改為：`{name_display}`。")

@bot.tree.command(name="poll", description="發起一個簡單的二選一投票")
@app_commands.describe(question="投票主題/問題", option1="選項 A", option2="選項 B")
async def poll(interaction: discord.Interaction, question: str, option1: str = "👍 同意", option2: str = "👎 反對"):
    embed = discord.Embed(title="📊 伺服器投票", description=f"**{question}**", color=discord.Color.blue())
    embed.add_field(name="1️⃣ 選項一", value=option1, inline=True)
    embed.add_field(name="2️⃣ 選項二", value=option2, inline=True)
    embed.set_footer(text=f"發起者：{interaction.user.name}")
    await interaction.response.send_message(embed=embed)
    message = await interaction.original_response()
    await message.add_reaction("1️⃣")
    await message.add_reaction("2️⃣")

# ==================== B. 成員身分組管理 ====================

@bot.tree.command(name="role_add", description="為成員添加指定的身分組 (僅限管理員)")
@app_commands.describe(member="目標成員", role="要給予的身分組")
@app_commands.checks.has_permissions(manage_roles=True)
async def role_add(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    if role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該身分組的層級比機器人高，我無法分發！", ephemeral=True)
        return
    if role in member.roles:
        await interaction.response.send_message(f"❓ **{member.name}** 已經擁有 `{role.name}` 身分組了。", ephemeral=True)
        return
    await member.add_roles(role)
    await interaction.response.send_message(f"✅ 成功將身分組 `{role.name}` 賦予給 **{member.name}**！")

@bot.tree.command(name="role_remove", description="從成員身上移除指定的身分組 (僅限管理員)")
@app_commands.describe(member="目標成員", role="要移除的身分組")
@app_commands.checks.has_permissions(manage_roles=True)
async def role_remove(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    if role >= interaction.guild.me.top_role:
        await interaction.response.send_message("❌ 錯誤：該身分組的層級比機器人高，我無法操縱！", ephemeral=True)
        return
    if role not in member.roles:
        await interaction.response.send_message(f"❓ **{member.name}** 本來就沒有 `{role.name}` 身分組。", ephemeral=True)
        return
    await member.remove_roles(role)
    await interaction.response.send_message(f"❌ 成功從 **{member.name}** 身上移除了 `{role.name}` 身分組。")

@bot.tree.command(name="role_info", description="查詢特定身分組的詳細資訊")
@app_commands.describe(role="想查詢的身分組")
async def role_info(interaction: discord.Interaction, role: discord.Role):
    embed = discord.Embed(title=f"🏷️ 身分組資訊：{role.name}", color=role.color)
    embed.add_field(name="ID", value=f"`{role.id}`", inline=True)
    embed.add_field(name="顏色色碼", value=f"`{role.color}`", inline=True)
    embed.add_field(name="擁有此身分人數", value=f"`{len(role.members)}` 人", inline=True)
    embed.add_field(name="是否單獨顯示", value="是" if role.hoist else "否", inline=True)
    embed.add_field(name="是否允許提及", value="是" if role.mentionable else "否", inline=True)
    embed.add_field(name="創建時間", value=f"<t:{int(role.created_at.timestamp())}:F>", inline=False)
    await interaction.response.send_message(embed=embed)

# ==================== C. 實用查詢與日誌 ====================

@bot.tree.command(name="server_info", description="查看本伺服器的詳細統計數據")
async def server_info(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f"🏰 {guild.name} 伺服器資訊", color=discord.Color.green())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="伺服器擁有者", value=f"{guild.owner.mention if guild.owner else '未知'}", inline=True)
    embed.add_field(name="伺服器 ID", value=f"`{guild.id}`", inline=True)
    embed.add_field(name="總人數", value=f"`{guild.member_count}` 人", inline=True)
    embed.add_field(name="文字頻道數", value=f"`{len(guild.text_channels)}` 個", inline=True)
    embed.add_field(name="語音頻道數", value=f"`{len(guild.voice_channels)}` 個", inline=True)
    embed.add_field(name="身分組數量", value=f"`{len(guild.roles)}` 個", inline=True)
    embed.add_field(name="加成等級 / 數量", value=f"等級 `{guild.premium_tier}` ({guild.premium_subscription_count} 個加成)", inline=False)
    embed.add_field(name="創建時間", value=f"<t:{int(guild.created_at.timestamp())}:F>", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="user_info", description="查詢特定成員或自己的詳細帳號資訊")
@app_commands.describe(member="要查詢的成員 (留空則查詢自己)")
async def user_info(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    target = member or interaction.user
    embed = discord.Embed(title=f"👤 使用者資訊：{target.name}", color=target.color)
    embed.set_thumbnail(url=target.display_avatar.url)
    embed.add_field(name="帳號名稱", value=target.name, inline=True)
    embed.add_field(name="ID", value=f"`{target.id}`", inline=True)
    embed.add_field(name="機器人？", value="是" if target.bot else "否", inline=True)
    embed.add_field(name="註冊 Discord 時間", value=f"<t:{int(target.created_at.timestamp())}:R>", inline=True)
    embed.add_field(name="加入本伺服器時間", value=f"<t:{int(target.joined_at.timestamp())}:R>", inline=True)
    
    roles = [role.mention for role in target.roles if role != interaction.guild.default_role]
    if len(roles) > 5:
        roles_display = ", ".join(roles[:5]) + f" 還有其他 {len(roles)-5} 個..."
    else:
        roles_display = ", ".join(roles)
        
    embed.add_field(name="身分組", value=roles_display if roles else "無身分組", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ping", description="測試機器人的網路連線延遲度")
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 乓！連線延遲：`{latency} ms`", ephemeral=True)

# ==================== D. 趣味互動與抽獎 ====================

@bot.tree.command(name="roll_user", description="從目前在線或指定身分組中隨機抽出一名幸運兒！")
@app_commands.describe(role="指定身分組 (選填，若指定則只從該身分組內抽獎)")
@app_commands.checks.has_permissions(manage_guild=True)
async def roll_user(interaction: discord.Interaction, role: Optional[discord.Role] = None):
    pool = role.members if role else interaction.guild.members
    pool = [m for m in pool if not m.bot]
    if not pool:
        await interaction.response.send_message("❌ 錯誤：找不到符合抽獎條件的成員！", ephemeral=True)
        return
    winner = random.choice(pool)
    scope_text = f"身分組 `{role.name}`" if role else "全伺服器"
    await interaction.response.send_message(f"🎉 **抽獎結果揭曉！**\n從 {scope_text} 中抽出的幸運兒是：{winner.mention} ！")

@bot.tree.command(name="運勢", description="測測你今天的運勢如何？")
async def fortune(interaction: discord.Interaction):
    fortunes = [
        "大吉 🌟 運勢爆棚！今天做什麼都會順風順水！",
        "吉 ✨ 運氣不錯，出門可能會撿到便宜或遇到好事。",
        "中吉 👍 平平安安就是福，保持好心情。",
        "小吉 👌 普普通通，今天適合腳踏實地做事。",
        "末吉 💨 運勢稍弱，說話前多想三秒鐘，能避開麻煩。",
        "凶 👁️ 哎呀，今天水逆。離愚蠢的人遠一點，多喝熱水。"
    ]
    result = random.choice(fortunes)
    await interaction.response.send_message(f"🔮 {interaction.user.mention} 今天的運勢求籤結果：\n➡️ **{result}**")

@bot.tree.command(name="擲骰子", description="擲出隨機數字骰子 (可自訂面數與數量)")
@app_commands.describe(dice_type="骰子面數", count="擲幾顆骰子 (最大 10 顆)")
async def dice(interaction: discord.Interaction, dice_type: int = 6, count: int = 1):
    if dice_type < 2 or count < 1 or count > 10:
        await interaction.response.send_message("❌ 錯誤：骰子面數至少要 2 面，數量必須在 1 到 10 顆之間！", ephemeral=True)
        return
    results = [random.randint(1, dice_type) for _ in range(count)]
    total = sum(results)
    await interaction.response.send_message(f"🎲 {interaction.user.name} 擲出了 `{count}` 顆 `{dice_type}` 面骰！\n明細：`{', '.join(map(str, results))}`\n🔢 **總和：{total}**")

# ==================== E. 特戰英豪選角指令 ====================

VALORANT_AGENTS = {
    "決鬥者": ["Jett 捷風", "Raze 雷茲", "Phoenix 菲尼克斯", "Reyna 芮娜", "Yoru 夜戮", "Neon 霓虹", "Iso 艾索"],
    "先鋒": ["Breach 破批達", "Sova 蘇法", "Skye 斯凱", "KAY/O 凱歐", "Fade 菲德", "Gekko 蓋克"],
    "控場者": ["Omen 歐門", "Brimstone 布史東", "Viper 薇蝮", "Astra 亞絲崔", "Harbor 海勃", "Clove 克羅芙"],
    "守衛": ["Sage 聖祈", "Cypher 賽佛", "Killjoy 奇樂", "Chamber 錢博爾", "Deadlock 呆洛克", "Vyse 薇絲"]
}

@bot.tree.command(name="特戰選角", description="隨機幫你決定一隻特戰英豪特務！")
async def valorant_random(interaction: discord.Interaction):
    all_agents = [agent for agents in VALORANT_AGENTS.values() for agent in agents]
    chosen_agent = random.choice(all_agents)
    agent_role = next((role for role, agents in VALORANT_AGENTS.items() if chosen_agent in agents), "未知職位")
    
    embed = discord.Embed(
        title="🎮 特戰英豪 隨機選角", 
        description="選角完成！這把就決定是你了！", 
        color=discord.Color.red()
    )
    embed.add_field(name="精選特務", value=f"🎯 **{chosen_agent}**", inline=False)
    embed.add_field(name="特務職位", value=f"🛡️ {agent_role}", inline=True)
    embed.set_footer(text=f"召喚師 {interaction.user.name} 的專屬推薦")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="特戰職位選角", description="指定職位（決鬥、控場、先鋒、守衛）隨機抽一隻角色")
@app_commands.describe(職位="請選擇你想抽的特務職位")
@app_commands.choices(職位=[
    app_commands.Choice(name="⚔️ 決鬥者 (Duelist)", value="決鬥者"),
    app_commands.Choice(name="👁️ 先鋒 (Initiator)", value="先鋒"),
    app_commands.Choice(name="☁️ 控場者 (Controller)", value="控場者"),
    app_commands.Choice(name="🧱 守衛 (Sentinel)", value="守衛")
])
async def valorant_role_random(interaction: discord.Interaction, 職位: app_commands.Choice[str]):
    selected_role = 職位.value
    chosen_agent = random.choice(VALORANT_AGENTS[selected_role])
    
    embed = discord.Embed(
        title="🎮 特戰英豪 職位指定選角", 
        description=f"已為您從 **{selected_role}** 中挑選最適合的特務！", 
        color=discord.Color.orange()
    )
    embed.add_field(name="精選特務", value=f"🔥 **{chosen_agent}**", inline=False)
    embed.add_field(name="鎖定職位", value=f"⚡ {selected_role}", inline=True)
    embed.set_footer(text=f"祝 {interaction.user.name} 這把穩定點掉對手！")
    await interaction.response.send_message(embed=embed)

# ==================== F. 管理員強制發言指令 ====================

@bot.tree.command(name="管理員說話", description="📢 強制以機器人名義幫你發言 (僅限最高管理員，結果全隱私)")
@app_commands.describe(
    text="你想讓機器人代替你說出來的文字內容",
    channel="想發送到的指定頻道 (選填，若不填則預設發在目前頻道)"
)
@app_commands.checks.has_permissions(administrator=True)
async def admin_say(interaction: discord.Interaction, text: str, channel: Optional[discord.TextChannel] = None):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ 安全性攔截：您不具備伺服器管理員權限，無法執行此核心指令！", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    target_channel = channel or interaction.channel

    try:
        if not target_channel.permissions_for(interaction.guild.me).send_messages:
            await interaction.followup.send(f"❌ 錯誤：機器人本身沒有在 {target_channel.mention} 頻道的發言權限！", ephemeral=True)
            return

        await target_channel.send(text)
        await interaction.followup.send(f"✅ 訊息已成功以機器人名義發送至 {target_channel.mention}！\n內容：{text}", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ 發送失敗，發生未知系統錯誤：`{e}`", ephemeral=True)

# ==================== 統一錯誤攔截系統 ====================

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ 錯誤：您沒有足夠的權限執行此管理指令！", ephemeral=True)
    elif isinstance(error, app_commands.BotMissingPermissions):
        await interaction.response.send_message("❌ 錯誤：機器人缺少必要權限，請檢查機器人身分組設定！", ephemeral=True)
    else:
        print(f"未預期的錯誤: {error}")
        if not interaction.response.is_done():
            await interaction.response.send_message("❌ 執行指令時發生未知的錯誤。", ephemeral=True)

# ==================== 啟動程式 ====================
if __name__ == "__main__":
    keep_alive()
    TOKEN = os.environ.get("DISCORD_TOKEN")
    if not TOKEN:
        raise ValueError("找不到 DISCORD_TOKEN 環境變數！請在 Render 後台設定。")
    bot.run(TOKEN)
