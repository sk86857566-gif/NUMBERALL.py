# NUMBERALL.py (FINAL VERSION)
import os
import json
import html
import asyncio
import requests
from bs4 import BeautifulSoup
from user_agent import generate_user_agent
from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
    ChatMemberHandler
)
from typing import Dict, Any

# ---------------- CONFIG ----------------
BOT_TOKEN = os.getenv("8311420974:AAElHo5HZ_EvW-PUrEDJvxZhn9RFq-bBXkc")  # Set in env: export BOT_TOKEN=YOUR_BOT_TOKEN
ADMIN_IDS = [8484892408]  # Replace with your Telegram ID
DATA_FILE = "data.json"

# APIs
MOBILE_API = "https://akash-api-number-plxa.vercel.app/api/number?num="
AADHAAR_API = "https://niloy-api.vercel.app/api?key=Niloy&aadhaar="
VEHICLE_API = "https://vehh2num.vercel.app/vehicle/"
IFSC_API = "https://ifsc.razorpay.com/"

BOT_USERNAME = "BotMasterHub_bot"

# ---------------- DATA ----------------
def ensure_data_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({"users": {}, "groups": {}, "pending_groups": {}}, f, indent=2)

def load_data() -> Dict[str, Any]:
    ensure_data_file()
    with open(DATA_FILE) as f:
        return json.load(f)

def save_data(data: Dict[str, Any]):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ---------------- USAGE RECORD ----------------
async def record_usage(update: Update):
    def _write():
        data = load_data()
        u = update.effective_user
        c = update.effective_chat

        if u:
            data["users"].setdefault(str(u.id), {"first_name": u.first_name or "", "count": 0})
            data["users"][str(u.id)]["count"] += 1

        if c and c.type in ["group", "supergroup"]:
            data["groups"].setdefault(str(c.id), {"title": c.title or "", "count": 0})
            data["groups"][str(c.id)]["count"] += 1

        save_data(data)

    await asyncio.to_thread(_write)

# ---------------- BUTTON ----------------
def add_group_button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🚬 𝑨𝑫𝑫 𝑮𝑹𝑶𝑼𝑷", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")]
    ])

# ---------------- SAFE REQUEST ----------------
async def safe_json_request(url):
    resp = await asyncio.to_thread(requests.get, url, timeout=15)
    resp.raise_for_status()
    return resp.json()

# ---------------- VEHICLE INFO ----------------
def get_vehicle_info(num):
    ua = generate_user_agent()
    headers = {"User-Agent": ua}
    r = requests.get(f"{VEHICLE_API}{num}", headers=headers, timeout=10)
    soup = BeautifulSoup(r.text, "html.parser")

    data = {
        "Vehicle Number": num,
        "Address": None,
        "City Name": None,
        "Phone": None,
        "Owner Name": None,
        "Model Name": None,
        "Fuel Type": None,
        "Registration Date": None,
        "powered_by": "@NeonPhantom_0",
    }

    for label in list(data.keys()):
        if label in ["Vehicle Number", "powered_by"]:
            continue
        div = soup.find("span", string=label)
        if div:
            parent = div.find_parent("div")
            if parent:
                p = parent.find("p")
                if p:
                    data[label] = p.get_text(strip=True)

    return data

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_usage(update)
    msg = (
        "✨ *𝑶𝑺𝑰𝑵𝑻 𝑰𝒏𝒕𝒆𝒍𝒍𝒊𝒈𝒆𝒏𝒄𝒆 𝑺𝒖𝒊𝒕𝒆* ✨\n\n"
        "🔎 *𝑨𝒗𝒂𝒊𝒍𝒂𝒃𝒍𝒆 𝑪𝒐𝒎𝒎𝒂𝒏𝒅𝒔*\n"
        "┏━━━━━━━━━━━━━━━━━━┓\n"
        "┃ • `/num <number>` — 𝑴𝒐𝒃𝒊𝒍𝒆 𝑫𝒆𝒕𝒂𝒊𝒍𝒔\n"
        "┃ • `/aad <aadhaar>` — 𝑨𝒂𝒅𝒉𝒂𝒂𝒓 𝑳𝒐𝒐𝒌𝒖𝒑\n"
        "┃ • `/car <vehicle>` — 𝑽𝒆𝒉𝒊𝒄𝒍𝒆 𝑹𝑪 𝑰𝒏𝒇𝒐\n"
        "┃ • `/ifsc <code>` — 𝑩𝒂𝒏𝒌 𝑰𝑭𝑺𝑪 𝑺𝒆𝒂𝒓𝒄𝒉\n"
        "┃ • `/infotg <username>` — 𝑻𝑮 𝑭𝑰𝑹 𝑰𝒏𝒇𝒐\n"
        "┗━━━━━━━━━━━━━━━━━━┛\n\n"
        "⚡ 𝑷𝒐𝒘𝒆𝒓𝒆𝒅 𝒃𝒚 *@NeonPhantom_0*"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=add_group_button())

# ---------------- NUM ----------------
async def num_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ 𝑼𝑺𝑬: /num <number>")
    num = context.args[0]
    status = await update.message.reply_text("🕵️ 𝑾𝒂𝒊𝒕 𝑵𝒖𝒎𝒃𝒆𝒓 𝑰𝒏𝒇𝒐.....")
    await record_usage(update)
    try:
        data = await safe_json_request(MOBILE_API + num)
        for bad in ["status", "source", "Channel", "powered_by"]:
            data.pop(bad, None)
        data["powered_by"] = "@NeonPhantom_0"
        json_text = json.dumps(data, indent=2, ensure_ascii=False)
        await status.edit_text(f"<pre>{html.escape(json_text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
    except Exception:
        await status.edit_text("⚠️ 𝑴𝒐𝒃𝒊𝒍𝒆 𝑺𝒆𝒓𝒗𝒆𝒓 𝑩𝒖𝒔𝒚!")

# ---------------- AADHAAR ----------------
async def aad_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ 𝑼𝑺𝑬: /aad <aadhaar>")
    aad = context.args[0]
    status = await update.message.reply_text("🪪 𝑾𝒂𝒊𝒕 𝒂𝒂𝒅𝒉𝒂𝒓 𝒊𝒏𝒇𝒐.....")
    await record_usage(update)
    try:
        data = await safe_json_request(f"{AADHAAR_API}{aad}&key=fxt")
        data["powered_by"] = "@NeonPhantom_0"
        json_text = json.dumps(data, indent=2, ensure_ascii=False)
        await status.edit_text(f"<pre>{html.escape(json_text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
    except Exception:
        await status.edit_text("⚠️ 𝒂𝒂𝒅𝒉𝒂𝒓 𝑺𝒆𝒓𝒗𝒆𝒓 𝑩𝒖𝒔𝒚!")

# ---------------- CAR ----------------
async def car_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ 𝑼𝑺𝑬: /car <vehicle>")
    num = context.args[0]
    status = await update.message.reply_text("🚗 𝑾𝒂𝒊𝒕 𝑣𝑒𝒉𝒊𝒄𝒍𝒆 𝒊𝒏𝒇𝒐...")
    await record_usage(update)
    try:
        info = await asyncio.to_thread(get_vehicle_info, num)
        json_text = json.dumps(info, indent=2, ensure_ascii=False)
        await status.edit_text(f"<pre>{html.escape(json_text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
    except Exception:
        await status.edit_text("⚠️ 𝑽𝒆𝒉𝒊𝒄𝒍𝒆 𝑺𝒆𝒓𝒗𝒆𝒓 𝑩𝒖𝒔𝒚!")

# ---------------- IFSC ----------------
async def ifsc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ 𝑼𝑺𝑬: /ifsc <code>")
    code = context.args[0]
    status = await update.message.reply_text("🏦 𝑾𝒂𝒊𝒕 𝑰𝑭𝑺𝑪 𝒄𝒐𝒅𝒆 𝑰𝒏𝒇𝒐...")
    await record_usage(update)
    try:
        data = await safe_json_request(IFSC_API + code)
        data["powered_by"] = "@NeonPhantom_0"
        json_text = json.dumps(data, indent=2, ensure_ascii=False)
        await status.edit_text(f"<pre>{html.escape(json_text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
    except Exception:
        await status.edit_text("⚠️ 𝑰𝑭𝑺𝑪 𝑺𝒆𝒓𝒗𝒆𝒓 𝑩𝒖𝒔𝒚!")

# ---------------- INFOTG ----------------
async def infotg_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ 𝑼𝑺𝑬: /infotg <username>")
    username = context.args[0].lstrip("@")
    status = await update.message.reply_text("🔎 𝑾𝒂𝒊𝒕... fetching TG FIR info")
    await record_usage(update)
    try:
        url = f"http://akashhacker.gt.tc/telegram.php?username={username}"
        resp = await asyncio.to_thread(requests.get, url, timeout=15)
        resp.raise_for_status()
        try:
            data = resp.json()
        except Exception:
            text = resp.text
            await status.edit_text(f"<pre>{html.escape(text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
            return
        if isinstance(data, dict):
            data.pop("status", None)
            data["powered_by"] = "@NeonPhantom_0"
        json_text = json.dumps(data, indent=2, ensure_ascii=False)
        await status.edit_text(f"<pre>{html.escape(json_text)}</pre>", parse_mode="HTML", reply_markup=add_group_button())
    except Exception:
        await status.edit_text("⚠️ 𝑺𝒆𝒓𝒗𝒆𝒓 𝑩𝒖𝒔𝒚 𝑜𝑟 𝑼𝑠𝑒𝑟 𝑵𝒐𝑡 𝑭𝒐𝒖𝒏𝒅.")

# ---------------- ADMIN /POST ----------------
async def post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user is None or user.id not in ADMIN_IDS:
        return
    context.user_data['awaiting_post'] = True
    await update.message.reply_text("📤 आपने /post चालू किया। बताइए — *आपको क्या पोस्ट करना है?* (टेक्स्ट या फोटो भेजें)", parse_mode="Markdown")

async def post_content_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user is None or user.id not in ADMIN_IDS:
        return
    if not context.user_data.get('awaiting_post'):
        return
    context.user_data['awaiting_post'] = False

    data = load_data()
    users = list(data.get("users", {}).keys())
    groups = list(data.get("groups", {}).keys())

    text = update.message.text or update.message.caption or ""
    photo_file_id = update.message.photo[-1].file_id if update.message.photo else None

    sent_to = {"users": 0, "groups": 0}
    failed = {"users": 0, "groups": 0}

    for uid in users:
        try:
            uid_int = int(uid)
            if photo_file_id:
                await context.bot.send_photo(chat_id=uid_int, photo=photo_file_id, caption=text or "")
            else:
                await context.bot.send_message(chat_id=uid_int, text=text if text else "‎")
            sent_to["users"] += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed["users"] += 1
            await asyncio.sleep(0.02)

    for gid in groups:
        try:
            gid_int = int(gid)
            if photo_file_id:
                await context.bot.send_photo(chat_id=gid_int, photo=photo_file_id, caption=text or "")
            else:
                await context.bot.send_message(chat_id=gid_int, text=text if text else "‎")
            sent_to["groups"] += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed["groups"] += 1
            await asyncio.sleep(0.02)

    report = (
        f"✅ पोस्ट भेजा गया।\n\n"
        f"Users delivered: {sent_to['users']}  (failed: {failed['users']})\n"
        f"Groups delivered: {sent_to['groups']}  (failed: {failed['groups']})\n"
    )
    await update.message.reply_text(report)

# ---------------- ADMIN GROUP APPROVAL ----------------
async def chat_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.chat_member.chat
    new_status = update.chat_member.new_chat_member.status
    bot_id = (await context.bot.get_me()).id

    if update.chat_member.new_chat_member.user.id == bot_id and new_status in ["member", "administrator"]:
        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=(
                        f"⚠️ Bot को नए group में add किया गया:\n"
                        f"Title: {chat.title}\n"
                        f"ID: {chat.id}\n\n"
                        "Admin, क्या आप इसे approve करना चाहते हैं?\n"
                        "✅ /approve_group <chat_id>\n"
                        "❌ /reject_group <chat_id>"
                    )
                )
            except:
                pass
        data = load_data()
        data.setdefault("pending_groups", {})[str(chat.id)] = chat.title
        save_data(data)

async def approve_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        return await update.message.reply_text("⚠️ USE: /approve_group <chat_id>")
    chat_id = context.args[0]
    data = load_data()
    pending = data.get("pending_groups", {})
    if chat_id in pending:
        data.setdefault("groups", {})[chat_id] = {"title": pending[chat_id], "count": 0}
        del pending[chat_id]
        save_data(data)
        await update.message.reply_text(f"✅ Group {chat_id} approved!")
    else:
        await update.message.reply_text("❌ Group not found in pending list.")

async def reject_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        return await update.message.reply_text("⚠️ USE: /reject_group <chat_id>")
    chat_id = context.args[0]
    data = load_data()
    pending = data.get("pending_groups", {})
    if chat_id in pending:
        del pending[chat_id]
        save_data(data)
        await update.message.reply_text(f"❌ Group {chat_id} rejected!")
        try:
            await context.bot.leave_chat(chat_id=int(chat_id))
        except:
            pass
    else:
        await update.message.reply_text("❌ Group not found in pending list.")

# ---------------- MAIN ----------------
def main():
    ensure_data_file()
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("num", num_cmd))
    app.add_handler(CommandHandler("aad", aad_cmd))
    app.add_handler(Command