import discord
from discord import app_commands
from discord.ext import commands
import random

# 1. 봇 권한 및 기본 설정
intents = discord.Intents.default()
intents.message_content = True 
intents.members = True  
bot = commands.Bot(command_prefix="!", intents=intents)

# 교육관 대기열 리스트
waiting_list = []

# 교육실 링크 데이터
ROOM_LINKS = {
    "교육실-1": "https://discord.com/channels/1492744762392838237/1492765362524000337",
    "교육실-2": "https://discord.com/channels/1492744762392838237/1492765381352357948",
    "교육실-3": "https://discord.com/channels/1492744762392838237/1495042514401493203",
    "교육실-4": "https://discord.com/channels/1492744762392838237/1495048771204288622",
    "교육실-5": "https://discord.com/channels/1492744762392838237/1495048832214372403",
    "교육실-6": "https://discord.com/channels/1492744762392838237/1495048888061661407"
}

@bot.event
async def on_ready():
    print(f'--- 봇 로그인 완료: {bot.user.name} ---')
    try:
        synced = await bot.tree.sync()
        print(f"슬래시 커맨드 {len(synced)}개 동기화 성공!")
    except Exception as e:
        print(f"동기화 에러 발생: {e}")

# [교육요청] 커맨드 - 랜덤 배정 및 링크 추가
@bot.tree.command(name="교육요청", description="교육 요청서를 작성합니다.")
@app_commands.describe(사유="교육을 신청하는 사유를 입력하세요", 증거="관련 링크를 입력하세요")
async def education_request(interaction: discord.Interaction, 사유: str, 증거: str):
    # 1. 대기열에서 랜덤 교육관 선택
    if waiting_list:
        assigned_instructor_id = random.choice(waiting_list)
        instructor_text = f"<@{assigned_instructor_id}>"
    else:
        instructor_text = "현재 대기 중인 교육관이 없습니다. (직접 문의)"

    # 2. 교육실 랜덤 선택 및 링크 매칭
    room_name = random.choice(list(ROOM_LINKS.keys()))
    room_link = ROOM_LINKS[room_name]

    # 최종 출력 메시지
    response_text = (
        f"**교육요청자:** <@{interaction.user.id}>\n"
        f"**요청사유:** {사유}\n"
        f"**증거:** {증거}\n"
        f"**배치된 교육관:** {instructor_text}\n"
        f"**배치된 교육실:** [{room_name}]({room_link})\n\n"
        f"<@&1492765245553377303>"
    )
    await interaction.response.send_message(content=response_text)

# [교육완료] 커맨드 - 업무교육단 전용
@bot.tree.command(name="교육완료", description="교육 완료 보고를 작성합니다.")
@app_commands.describe(교육이수자="교육을 받은 사람을 @멘션하거나 적어주세요", 증거="관련 링크를 입력하세요")
@app_commands.checks.has_any_role(1492765245553377303)
async def education_complete(interaction: discord.Interaction, 교육이수자: str, 증거: str):
    response_text = (
        f"**교육이수자:** {교육이수자}\n"
        f"**교육확인자:** <@{interaction.user.id}>\n"
        f"**증거:** {증거}"
    )
    # 교육 완료 시 대기열에서 본인 삭제
    if interaction.user.id in waiting_list:
        waiting_list.remove(interaction.user.id)
    await interaction.response.send_message(content=response_text)

# [교육대기] 커맨드 - 업무교육단 전용
@bot.tree.command(name="교육대기", description="업무교육단 대기열에 본인을 추가합니다.")
@app_commands.checks.has_any_role(1492765245553377303)
async def education_wait_add(interaction: discord.Interaction):
    if interaction.user.id not in waiting_list:
        waiting_list.append(interaction.user.id)
        await interaction.response.send_message("✅ 현재 업무교육단 대기열에 추가되었습니다!", ephemeral=True)
    else:
        await interaction.response.send_message("이미 대기열에 등록되어 있습니다.", ephemeral=True)

# [대기취소] 커맨드 - 업무교육단 전용
@bot.tree.command(name="대기취소", description="대기열에서 본인을 제거합니다.")
@app_commands.checks.has_any_role(1492765245553377303)
async def education_wait_cancel(interaction: discord.Interaction):
    if interaction.user.id in waiting_list:
        waiting_list.remove(interaction.user.id)
        await interaction.response.send_message("✅ 대기열에서 정상적으로 제거되었습니다.", ephemeral=True)
    else:
        await interaction.response.send_message("현재 대기열에 등록되어 있지 않습니다.", ephemeral=True)

# [교육관대기열] 커맨드 - 누구나 확인 가능
@bot.tree.command(name="교육관대기열", description="현재 대기 중인 업무교육단을 확인합니다.")
async def education_show_list(interaction: discord.Interaction):
    if not waiting_list:
        await interaction.response.send_message("현재 대기중인 업무교육단이 없습니다!")
    else:
        mentions = [f"<@{uid}>" for uid in waiting_list]
        response_text = "**현재 대기중인 업무교육단**\n" + ", ".join(mentions)
        await interaction.response.send_message(response_text)

# 에러 처리 (권한 부족 등)
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingAnyRole):
        await interaction.response.send_message("❌ 이 명령어를 사용할 권한이 없습니다!", ephemeral=True)

bot.run(os.environ.get('DISCORD_TOKEN'))