import random
import urllib.parse
import os
import json
import threading
import time
import urllib.request
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

import os
USERS_FILE = "/data/users.json" if os.path.exists("/data") else "users.json"
users = set()
users_names = {}
users_points = {}
users_last_daily = {}

# 👇 10 САВОЛИ ТУ - ИЛОВА ШУД!
GAME_QUESTIONS = [
    {"q": "(4⁰ + 4⁰ + 4⁰)⁵ · 3² / 9² = ?", "options": [9, 18, 27, 81], "ans": 27},
    {"q": "(2⁰ + 2⁰)⁴ · 3² / 2² = ?", "options": [16, 36, 24, 48], "ans": 36},
    {"q": "(5⁰ + 5⁰ + 5⁰)² · 2³ / 3² = ?", "options": [12, 8, 9, 6], "ans": 8},
    {"q": "(3⁰ + 3⁰)⁵ · 5⁰ + 10 = ?", "options": [32, 22, 42, 52], "ans": 42},
    {"q": "(6⁰ + 6⁰ + 6⁰ + 6⁰)³ / 8² · 2² = ?", "options": [4, 8, 16, 2], "ans": 4},
    {"q": "(10⁰ + 10⁰)³ · 7² / 7² = ?", "options": [16, 8, 2, 4], "ans": 8},
    {"q": "(2⁰ + 2⁰ + 2⁰ + 2⁰ + 2⁰)² · 3³ / 5² = ?", "options": [25, 9, 27, 81], "ans": 27},
    {"q": "(8⁰)¹⁰ + 3⁰ · 5² = ?", "options": [25, 26, 27, 24], "ans": 26},
    {"q": "(1⁰ + 2⁰ + 3⁰)⁴ / 3² · 3 = ?", "options": [9, 81, 27, 3], "ans": 27},
    {"q": "(9⁰ + 9⁰)² · 10² / 2² = ?", "options": [50, 200, 100, 400], "ans": 100},
    {"q": "(5⁰ + 5⁰)⁴ · 2⁰ + 5 = ?", "options": [21, 20, 22, 25], "ans": 21},
    {"q": "(7⁰ + 7⁰ + 7⁰)² · 5² / 3² = ?", "options": [25, 20, 30, 15], "ans": 25},
    {"q": "(2⁰ + 2⁰)⁶ / 8² · 10 = ?", "options": [10, 8, 12, 20], "ans": 10},
    {"q": "(9⁰ + 9⁰ + 9⁰)² · 4² / 6² = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(4⁰ + 4⁰ + 4⁰ + 4⁰)² · 2³ / 4² = ?", "options": [8, 4, 16, 2], "ans": 8},
    {"q": "(3⁰ + 3⁰)⁴ · 5⁰ + 4 = ?", "options": [20, 18, 22, 16], "ans": 20},
    {"q": "(8⁰ + 8⁰)² · 10² / 5² = ?", "options": [16, 12, 20, 8], "ans": 16},
    {"q": "(2⁰ + 2⁰ + 2⁰)⁴ · 2² / 9² = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(5⁰ + 5⁰ + 5⁰ + 5⁰)² · 3² / 4² = ?", "options": [9, 12, 6, 8], "ans": 9},
    {"q": "(7⁰ + 7⁰)⁵ / 4² · 2 = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(10⁰ + 10⁰ + 10⁰)² · 2³ / 3² = ?", "options": [8, 6, 10, 12], "ans": 8},
    {"q": "(4⁰ + 4⁰)³ · 6² / 12² = ?", "options": [2, 4, 6, 8], "ans": 2},
    {"q": "(6⁰ + 6⁰ + 6⁰)³ / 3² · 3 = ?", "options": [9, 6, 12, 3], "ans": 9},
    {"q": "(2⁰ + 2⁰)³ · 5² / 5² = ?", "options": [8, 6, 10, 4], "ans": 8},
    {"q": "(9⁰ + 9⁰)⁴ / 2² · 2 = ?", "options": [8, 6, 10, 4], "ans": 8},
    {"q": "(3⁰ + 3⁰ + 3⁰ + 3⁰)³ / 8² · 4 = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(5⁰ + 5⁰)² · 7² / 7² = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(8⁰ + 8⁰ + 8⁰)² · 2² / 3² = ?", "options": [4, 8, 2, 6], "ans": 4},
    {"q": "(4⁰ + 4⁰ + 4⁰)⁴ / 9² · 9 = ?", "options": [9, 6, 12, 3], "ans": 9},
    {"q": "(6⁰ + 6⁰)² · 10² / 4² = ?", "options": [25, 20, 30, 15], "ans": 25},
    {"q": "(2⁰ + 2⁰ + 2⁰ + 2⁰)³ · 3² / 8² = ?", "options": [9, 6, 12, 3], "ans": 9},
    {"q": "(10⁰ + 10⁰)² · 3³ / 2² = ?", "options": [27, 20, 30, 25], "ans": 27},
    {"q": "(3⁰ + 3⁰)³ · 4² / 8² = ?", "options": [2, 4, 6, 8], "ans": 2},
    {"q": "(9⁰ + 9⁰ + 9⁰ + 9⁰)² · 2² / 8² = ?", "options": [1, 2, 4, 8], "ans": 1},
    {"q": "(4⁰ + 4⁰)⁵ / 4² · 3 = ?", "options": [6, 4, 8, 10], "ans": 6},
    {"q": "7 · 8 - 6 = ?", "options": [50, 52, 48, 54], "ans": 50},
    {"q": "12 · 3 + 14 = ?", "options": [50, 48, 52, 46], "ans": 50},
    {"q": "9² - 31 = ?", "options": [50, 48, 52, 49], "ans": 50},
    {"q": "100 / 4 + 25 = ?", "options": [50, 45, 55, 40], "ans": 50},
    {"q": "6 · 7 + 8 = ?", "options": [50, 48, 52, 46], "ans": 50},
    {"q": "15 · 3 - 5 = ?", "options": [40, 38, 42, 45], "ans": 40},
    {"q": "8 · 8 - 14 = ?", "options": [50, 48, 52, 49], "ans": 50},
    {"q": "72 / 6 + 18 = ?", "options": [30, 28, 32, 25], "ans": 30},
    {"q": "5³ - 25 = ?", "options": [100, 95, 105, 90], "ans": 100},
    {"q": "11 · 4 + 6 = ?", "options": [50, 48, 52, 44], "ans": 50},
    {"q": "90 - 7 · 5 = ?", "options": [55, 50, 60, 45], "ans": 55},
    {"q": "3 · 15 + 15 = ?", "options": [60, 55, 65, 50], "ans": 60},
    {"q": "120 / 3 - 10 = ?", "options": [30, 25, 35, 20], "ans": 30},
    {"q": "9 · 6 - 4 = ?", "options": [50, 48, 52, 54], "ans": 50},
]
user_game = {}

FORMULAS = {
    "area": ["1. Квадрат: S = a²","2. Росткунҷа: S = a · b","3. Секунҷа: S = (a · h) / 2","4. Параллелограмм: S = a · h","5. Ромб: S = (d1 · d2) / 2","6. Трапеция: S = (a+b) · h / 2","7. Доира: S = 3,14 · r²","8. Сектор: S = (3,14 · r² · α) / 360","9. Сатҳи куб: S = 6 · a²","10. Сатҳи параллелепипед: S = 2 · (a·b + b·c + a·c)"],
    "perim": ["1. Квадрат: P = 4 · a","2. Росткунҷа: P = 2 · (a+b)","3. Секунҷа: P = a+b+c","4. Параллелограмм: P = 2 · (a+b)","5. Ромб: P = 4 · a","6. Трапеция: P = a+b+c+d","7. Доира: C = 2 · 3,14 · r","8. Доира: C = 3,14 · d","9. Нимдоира: P = 3,14 · r + 2r","10. Бисёркунҷа: P = n · a"],
    "volume": ["1. Куб: V = a³","2. Параллелепипед: V = a · b · c","3. Призма: V = Sасос · h","4. Пирамида: V = (Sасос · h) / 3","5. Силиндр: V = 3,14 · r² · h","6. Конус: V = (3,14 · r² · h) / 3","7. Кура: V = (4 · 3,14 · r³) / 3","8. 1 л = 1 дм³","9. 1 м³ = 1000 л","10. 1 см³ = 1 мл"],
    "actions": ["1. a + 0 = a","2. a - 0 = a","3. a · 1 = a","4. a / 1 = a","5. a · 0 = 0","6. a + b = b + a","7. a · b = b · a","8. (a+b)+c = a+(b+c)","9. (a · b) · c = a · (b · c)","10. a · (b+c) = a · b + a · c"],
    "fraction": ["1. 1/2 + 1/2 = 1","2. a/b + c/b = (a+c)/b","3. a/b - c/b = (a-c)/b","4. a/b · c/d = (a · c)/(b · d)","5. a/b / c/d = a/b · d/c","6. 1/2 = 0,5","7. 1/4 = 0,25","8. 3/4 = 0,75","9. 1/10 = 0,1","10. Касри нодуруст: 5/3 = 1 2/3"],
    "percent": ["1. 1% = 1/100","2. 50% = 1/2","3. 25% = 1/4","4. 10% = 1/10","5. 100% = 1","6. Фоиз аз адад: 20% аз 100 = 20","7. Адад аз фоиз: 20 = 20% => 100","8. Зиёдшавӣ: 100 + 10% = 110","9. Камшавӣ: 100 - 10% = 90","10. Тахфиф: 200 - 10% = 180"],
    "speed": ["1. S = v · t","2. v = S / t","3. t = S / v","4. 1 км = 1000 м","5. 1 соат = 60 дақ","6. 1 дақ = 60 сония","7. 1 км/соат = 1000м / 3600с","8. Суръати миёна: v = Sумум / tумум","9. Суръати наздикшавӣ: v1+v2","10. Суръати дуршавӣ: v1+v2"],
    "average": ["1. Миёна: (a+b) / 2","2. Миёнаи 3 адад: (a+b+c) / 3","3. Миёна: сумма / шумораи ададҳо","4. Миёнаи 2,4,6 = 4","5. Медиана - адади миёна","6. Мода - адади бештар такроршаванда","7. Диапазон: макс - мин","8. Сумма: a1+a2+...+an","9. 1+2+...+100 = 5050","10. 1+2+...+n = n · (n+1) / 2"],
    "triangle": ["1. Пифагор: a² + b² = c²","2. Секунҷаи баробар: ҳама тарафҳо баробар","3. Секунҷаи баробарпаҳлӯ: 2 тараф баробар","4. Кунҷҳои секунҷа: 180°","5. Кунҷи рост: 90°","6. Кунҷи тез: < 90°","7. Кунҷи кунд: > 90°","8. 1 градус = 60'","9. Гипотенуза - тарафи калонтарин","10. Катет - тарафи хурд"],
    "other": ["1. 1 м = 100 см","2. 1 км = 1000 м","3. 1 кг = 1000 г","4. 1 т = 1000 кг","5. 1 л = 1000 мл","6. 1 га = 10000 м²","7. 1 ар = 100 м²","8. 2²=4, 3²=9, 4²=16, 5²=25","9. 2³=8, 3³=27, 4³=64, 5³=125","10. 10²=100, 10³=1000"],
}

def load_users():
    global users, users_names, users_points, users_last_daily
    try:
        bin_id = os.environ.get("JSONBIN_ID")
        key = os.environ.get("JSONBIN_KEY")
        if not bin_id: return
        req = urllib.request.Request(f"https://api.jsonbin.io/v3/b/{bin_id}/latest", headers={"X-Master-Key": key})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.load(r)["record"]
            if isinstance(data, dict): data = data.get("users", [])
            for u in data:
                users.add(u["id"])
                users_names[u["id"]] = u["name"]
                users_points[u["id"]] = u.get("points", 0)
                users_last_daily[u["id"]] = u.get("last_daily", "")
    except Exception as e:
        print(f"load хато: {e}")

def save_users():
    try:
        bin_id = os.environ.get("JSONBIN_ID")
        key = os.environ.get("JSONBIN_KEY")
        if not bin_id: return
        data = [{"id": uid, "name": users_names.get(uid, ""), "points": users_points.get(uid, 0), "last_daily": users_last_daily.get(uid, "")} for uid in users]
        req = urllib.request.Request(f"https://api.jsonbin.io/v3/b/{bin_id}", data=json.dumps(data).encode(), headers={"Content-Type": "application/json", "X-Master-Key": key}, method="PUT")
        urllib.request.urlopen(req, timeout=5)
    except Exception as e:
        print(f"save хато: {e}")

def add_points(uid, points):
    users_points[uid] = users_points.get(uid, 0) + points
    save_users()
    return users_points[uid]

def main_menu():
    return [
        [InlineKeyboardButton("📚 Дарсҳо", callback_data="lessons"),
         InlineKeyboardButton("🎥 Видеодарсҳо", callback_data="videos")],
        [InlineKeyboardButton("📝 Тестҳо", callback_data="tests"),
         InlineKeyboardButton("🧮 Формулаҳо", callback_data="formulas")],
        [InlineKeyboardButton("🏆 Рейтинг", callback_data="rating"),
         InlineKeyboardButton("💬 Чати хонандагон", callback_data="chat")],
        [InlineKeyboardButton("📁 Маводҳои иловагӣ", callback_data="extra"),
         InlineKeyboardButton("🆘 Ёрдам", callback_data="help")],
        [InlineKeyboardButton("❓ Саволҳои иловагӣ (AI)", callback_data="ai_info")],
        [InlineKeyboardButton("🎮 БОЗИҲОИ МАТЕМАТИКӢ", callback_data="math_games")],
    ]
def to_tajik(text):
    lugat = {"квадрат": "мураббаъ", "треугольник": "секунҷа", "задача": "масъала", "решение": "ҳал", "ответ": "ҷавоб", "площадь": "масоҳат", "давайте": "биёед", "значит": "яъне", "например": "масалан"}
    for rus, taj in lugat.items():
        text = text.replace(rus, taj)
    return text

def ask_gemini(question):
    try:
        q = question.strip().replace(" ", "").replace("чандмешавад?", "").replace("?", "")
        if q.replace("+","").replace("-","").replace("*","").replace("·","").replace("/","").replace(".","").isdigit() and len(q) > 0:
            result = eval(q.replace("·","*"))
            return f"{question} = {result} ✅\n\nМан инро худам ҳисоб кардам! 🧮"
    except:
        pass
    try:
        from openai import OpenAI
        openai_key = os.environ.get("OPENAI_API_KEY")
        if not openai_key:
            return "ERROR_NO_KEY"
        client = OpenAI(api_key=openai_key)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Ту муаллими тоҷики математика ҳастӣ, номат Донишфазо. Ту ТОҶИК ҳастӣ! ФАҚАТ бо забони ТОҶИКӢ бо ҳарфҳои кириллӣ ҷавоб деҳ: ғ, қ, ҳ, ҷ, ӯ, ӣ. Калимаҳои РУСӢ комилан МАНЪ аст! Ба ҷои квадрат - мураббаъ, ба ҷои треугольник - секунҷа, ба ҷои задача - масъала, ба ҷои решение - ҳал, ба ҷои ответ - ҷавоб бигӯ. Кӯтоҳ, содда, мисли ба хонандаи синфи 5 фаҳмон. Ситорача ** нанавиш."},
                {"role": "user", "content": question}
            ],
            max_tokens=400
        )
        return to_tajik(resp.choices[0].message.content)
    except Exception as e:
        print(f"OpenAI хато: {e}")
        return "ERROR_AI"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    users.add(user.id)
    users_names[user.id] = user.first_name
    if user.id not in users_points:
        users_points[user.id] = 0
    today = str(date.today())
    daily_msg = ""
    if users_last_daily.get(user.id) != today:
        users_last_daily[user.id] = today
        new_points = add_points(user.id, 5)
        daily_msg = f"\n\n🎁 Бонуси рӯзона: +5 балл! Балли ту: {new_points} ⭐"
    save_users()
    await update.message.reply_text(f"Салом! Хуш омадӣ ба Донишфазо! 🎉\n\nМан ёрдамчии ту дар математика ҳастам.\nДонишфазо — аввалин бот барои математикҳои тоҷик! 🇹🇯{daily_msg}")
    await update.message.reply_text("👇 Меню - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(main_menu()))

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    names = "\n".join([f"👤 {name}" for name in users_names.values()])
    if not names:
        names = "Ҳанӯз касе нест"
    await update.message.reply_text(f"📊 Омори Донишфазо:\n\n👥 Ҳамагӣ: {len(users)} нафар /start додаанд!\n\n{names}")

async def hisob(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"👥 Ҳозир дар боти ДонишФазо:\n\n🎉 {len(users)} нафар /start додаанд!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat.type != "private":
        return
    question = update.message.text
    await update.message.reply_text("Фикр мекунам... 🤔")
    answer = ask_gemini(question)
    if answer == "ERROR_NO_KEY":
        await update.message.reply_text("⚠️ Муаллима! Ключи AI дар Render насб нашудааст! 🙏")
        return
    if answer == "ERROR_AI":
        await update.message.reply_text("Ҳозир AI банд аст, 1 дақиқа баъд боз кӯшиш кун. 🙏\n\nАммо ту метавонӣ саволҳои оддиро пурсӣ, масалан: 2+2")
        return
    new_points = add_points(update.message.from_user.id, 2)
    await update.message.reply_text(answer)
    await update.message.reply_text(f"⭐ +2 балл барои савол! Балли ту: {new_points}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    uid = query.from_user.id
    if data == "back_menu":
        await query.edit_message_text("👇 Меню - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(main_menu()))
    elif data == "math_games":
        keyboard = [[InlineKeyboardButton("🧮 ҲИСОБ КУН", callback_data="game_hisob")],[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("🎮 БОЗИҲОИ МАТЕМАТИКӢ\n\nЯк бозиро интихоб кун! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "game_hisob":
        user_game[uid] = {"score": 0, "q_num": 0, "questions": random.sample(GAME_QUESTIONS, 10)}
        q = user_game[uid]["questions"][0]
        user_game[uid]["q_start"] = time.time()
        keyboard = [[InlineKeyboardButton(str(o), callback_data=f"game_ans_{o}") for o in q["options"][:2]],[InlineKeyboardButton(str(o), callback_data=f"game_ans_{o}") for o in q["options"][2:]]]
        await query.edit_message_text(f"🧮 ҲИСОБ КУН - Мисоли 1/10\n\n{q['q']}\n\n⚠️ ОГОҲӢ: Ба ҳар як мисол 60 сония вақт дода мешавад! ⏰\nШитоб кун! 💪", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("game_ans_"):
        game = user_game.get(uid)
        if not game:
            await query.edit_message_text("Бозиро аз нав оғоз кун! 👇", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎮 Бозиҳо", callback_data="math_games")]]))
            return
        if time.time() - game["q_start"] > 60:
            await query.edit_message_text("⏰ Вақт тамом шуд! 60 сония гузашт! 😢\n\nИн мисол ҳисоб нашуд.\n🔄 Боз кӯшиш кун!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 Аз нав", callback_data="game_hisob")]]))
            return
        chosen = int(data.split("_")[-1])
        current_q = GAME_QUESTIONS[game["q_num"]]
        if chosen == current_q["ans"]:
            game["score"] += 1
        game["q_num"] += 1
        if game["q_num"] >= 10:
            score = game["score"]
            del user_game[uid]
            add_points(uid, score)
            keyboard = [[InlineKeyboardButton("🔄 Боз кӯшиш кун", callback_data="game_hisob")],[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
            if score == 10:
                await query.message.reply_photo(photo=open("cert1.jpg", "rb"), caption="🥇 Офарин! Ту Ҷойи 1-ро гирифтӣ! 🎉", reply_markup=InlineKeyboardMarkup(keyboard))
            elif score >= 8:
                await query.message.reply_photo(photo=open("cert2.jpg", "rb"), caption=f"🥈 Беҳтарин! Ту Ҷойи 2-ро гирифтӣ! {score}/10", reply_markup=InlineKeyboardMarkup(keyboard))
            elif score >= 6:
                await query.message.reply_photo(photo=open("cert3.jpg", "rb"), caption=f"🥉 Хеле хуб! Ту Ҷойи 3-ро гирифтӣ! {score}/10", reply_markup=InlineKeyboardMarkup(keyboard))
            else:
                await query.edit_message_text(f"😢 Рӯҳафтода нашав!\n\nТу {score}/10 ҳал кардӣ.\n\n💪 Боз кӯшиш кун - ту метавонӣ!", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        q = game["questions"][game["q_num"]]
        game["q_start"] = time.time()
        keyboard = [[InlineKeyboardButton(str(o), callback_data=f"game_ans_{o}") for o in q["options"][:2]],[InlineKeyboardButton(str(o), callback_data=f"game_ans_{o}") for o in q["options"][2:]]]
        await query.edit_message_text(f"🧮 ҲИСОБ КУН - Мисоли {game['q_num']+1}/10\n\n{q['q']}\n\n⚠️ ОГОҲӢ: 60 сония вақт дорӣ! ⏰\n✅ Дуруст: {game['score']}", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "rating":
        sorted_users = sorted(users_points.items(), key=lambda x: x[1], reverse=True)
        text = "🏆 РЕЙТИНГ - Беҳтаринҳо!\n\n"
        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        for i, (uid2, points) in enumerate(sorted_users[:10]):
            name = users_names.get(uid2, "Хонанда")
            medal = medals[i] if i < len(medals) else f"{i+1}."
            text += f"{medal} {name} — {points} балл\n"
        if not sorted_users:
            text += "Ҳанӯз касе балл нагирифтааст. Аввалин шав! 💪"
        my_points = users_points.get(uid, 0)
        text += f"\n⭐ Балли ту: {my_points}\n\n💡 Чӣ хел балл гирем?\n📝 Тест = +10\n📚 Дарс = +5\n❓ Савол ба AI = +2\n🎁 Ҳар рӯз = +5"
        keyboard = [[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "chat":
        keyboard = [
            [InlineKeyboardButton("💬 Ворид шудан ба Чат", url="https://t.me/donishfazo_chat")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("💬 Чати хонандагон\n\nДар ин ҷо хонандагон:\n✅ Савол медиҳанд\n✅ Якҷоя масъала ҳал мекунанд\n✅ Натиҷаҳояшонро мефиристанд\n\nБа чат ҳамроҳ шав! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "ai_info":
        keyboard = [[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("❓ Саволҳои иловагӣ (AI)\n\nҲар саволеро, ки дорӣ - дар ин ҷо навишта равон кун! ✍️\n\nМасалан:\n• 2 + 2 чанд мешавад?\n• Теоремаи Пифагор чист?\n• Масоҳати секунҷаро чӣ хел ёбем?\n\nМан ҳозир ҷавоб медиҳам! 🤖\nҲар савол +2 балл! ⭐", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "lessons":
        keyboard = [[InlineKeyboardButton(f"Синфи {i}", callback_data=f"grade_{i}") for i in range(5, 8)],
                    [InlineKeyboardButton(f"Синфи {i}", callback_data=f"grade_{i}") for i in range(8, 12)],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("📚 Дарсҳо - Синфро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "videos":
        keyboard = [[InlineKeyboardButton(f"Синфи {i}", callback_data=f"video_{i}") for i in range(5, 8)],
                    [InlineKeyboardButton(f"Синфи {i}", callback_data=f"video_{i}") for i in range(8, 12)],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("🎥 Видеодарсҳо - Синфро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "tests":
        keyboard = [
            [InlineKeyboardButton("5️⃣ Синфи 5", callback_data="test_class_5"),
             InlineKeyboardButton("6️⃣ Синфи 6", callback_data="test_class_6")],
            [InlineKeyboardButton("7️⃣ Синфи 7", callback_data="test_class_7"),
             InlineKeyboardButton("8️⃣ Синфи 8", callback_data="test_class_8")],
            [InlineKeyboardButton("9️⃣ Синфи 9", callback_data="test_class_9"),
             InlineKeyboardButton("🔟 Синфи 10", callback_data="test_class_10")],
            [InlineKeyboardButton("1️⃣1️⃣ Синфи 11", callback_data="test_class_11")],
            [InlineKeyboardButton("⬅️ Ба Худро бисанҷ", callback_data="check_self")],
        ]
        await query.edit_message_text("📝 ТЕСТ\n\nСинфатро интихоб кун! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("test_class_"):
        sinf = data.split("_")[-1]
        keyboard = [
            [InlineKeyboardButton("▶️ Оғоз кардан!", callback_data=f"start_test_{sinf}")],
            [InlineKeyboardButton("⬅️ Ба синфҳо", callback_data="tests")],
        ]
        await query.edit_message_text(f"📝 Тест - Синфи {sinf}\n\nТайёрӣ? 💪", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "formulas":
        keyboard = [
            [InlineKeyboardButton("📐 Масоҳат (10)", callback_data="f_area")],
            [InlineKeyboardButton("📏 Периметр (10)", callback_data="f_perim")],
            [InlineKeyboardButton("🧊 Ҳаҷм (10)", callback_data="f_volume")],
            [InlineKeyboardButton("➕ Амалҳо (10)", callback_data="f_actions")],
            [InlineKeyboardButton("🍕 Касрҳо (10)", callback_data="f_fraction")],
            [InlineKeyboardButton("🔢 Фоиз (10)", callback_data="f_percent")],
            [InlineKeyboardButton("⚡ Суръат (10)", callback_data="f_speed")],
            [InlineKeyboardButton("📊 Миёна (10)", callback_data="f_average")],
            [InlineKeyboardButton("🔺 Секунҷа (10)", callback_data="f_triangle")],
            [InlineKeyboardButton("⭐ Дигар (10)", callback_data="f_other")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("🧮 100 ФОРМУЛА - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("f_"):
        key = data[2:]
        names = {"area":"📐 Масоҳат", "perim":"📏 Периметр", "volume":"🧊 Ҳаҷм", "actions":"➕ Амалҳо", "fraction":"🍕 Касрҳо", "percent":"🔢 Фоиз", "speed":"⚡ Суръат", "average":"📊 Миёна", "triangle":"🔺 Секунҷа", "other":"⭐ Дигар"}
        text = f"{names.get(key,'Формулаҳо')}:\n\n" + "\n".join(FORMULAS.get(key, []))
        keyboard = [[InlineKeyboardButton("⬅️ Ба 100 формула", callback_data="formulas")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "extra":
        keyboard = [
            [InlineKeyboardButton("📖 Китобҳо", callback_data="books")],
            [InlineKeyboardButton("📊 Ҷадвалҳо", callback_data="tables")],
            [InlineKeyboardButton("✍️ Машқҳои иловагӣ", callback_data="exercises")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("📁 Маводҳои иловагӣ - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "books":
        keyboard = [
            [InlineKeyboardButton("5️⃣ Синфи 5", callback_data="book_5"),
             InlineKeyboardButton("6️⃣ Синфи 6", callback_data="book_6")],
            [InlineKeyboardButton("7️⃣ Синфи 7", callback_data="book_7"),
             InlineKeyboardButton("8️⃣ Синфи 8", callback_data="book_8")],
            [InlineKeyboardButton("9️⃣ Синфи 9", callback_data="book_9"),
             InlineKeyboardButton("🔟 Синфи 10", callback_data="book_10")],
            [InlineKeyboardButton("1️⃣1️⃣ Синфи 11", callback_data="book_11")],
            [InlineKeyboardButton("⬅️ Ба маводҳо", callback_data="extra")],
        ]
        await query.edit_message_text("📖 КИТОБҲО\n\nСинфатро интихоб кун! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("book_"):
        sinf = data.split("_")[1]
        links = {"5": {"Математика": 4}, "6": {"Математика": 6}, "7": {"Алгебра": 7, "Геометрия": 8}, "8": {"Алгебра": 9, "Геометрия": 11}, "9": {"Алгебра": 12, "Геометрия": 13}, "10": {"Алгебра": 14, "Геометрия": 15}, "11": {"Алгебра": 16, "Геометрия": 17}}
        keyboard = []
        for nom, mid in links.get(sinf, {}).items():
            keyboard.append([InlineKeyboardButton(f"📖 {nom} Синфи {sinf} - Кушо!", url=f"https://t.me/donishfazo_qm_baza/{mid}")])
        keyboard.append([InlineKeyboardButton("⬅️ Ба китобҳо", callback_data="books")])
        await query.edit_message_text(f"📖 Китобҳои Синфи {sinf}\n\nТугмаро пахш кун - китоб мустақим мекушояд! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "tables":
        keyboard = [
            [InlineKeyboardButton("🧮 Ҷадвали зарб (расм)", callback_data="jadval_rasm")],
            [InlineKeyboardButton("📐 Теоремаи Пифагор (расм)", callback_data="table_pifagor")],
            [InlineKeyboardButton("⬅️ Ба маводҳо", callback_data="extra")],
        ]
        await query.edit_message_text("📊 Ҷадвалҳо:\n\nҶадвали зарбро бо расм дидан мехоҳӣ? 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "jadval_rasm":
        keyboard = [[InlineKeyboardButton("⬅️ Ба ҷадвалҳо", callback_data="tables")]]
        photo_url = "https://raw.githubusercontent.com/madinakahhorova97-bit/donishfazo-bot/main/IMG-20261219-WA0444.jpg"
        await query.message.reply_photo(photo=photo_url, caption="🧮 ҶАДВАЛИ ЗАРБ", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "table_pifagor":
        await query.message.reply_photo(
        photo=open("IMG-20261219-WA4801.jpg", "rb"),
        caption="📐 Теоремаи Пифагор!\n\na² + b² = c² 💪",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Ба ҷадвалҳо", callback_data="tables")]])
    )
    elif data == "exercises":
        await query.edit_message_text("✍️ Машқҳои иловагӣ ба наздикӣ илова мешаванд!")
    elif data == "help":
        keyboard = [
            [InlineKeyboardButton("✍️ Ба муаллима навиштан", url="https://t.me/mad1na_qahhorova")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("🆘 Ёрдам:\n\n📚 Дарсҳо - мавзӯъҳоро хондан\n🎥 Видеодарсҳо - видео тамошо кардан\n📝 Тестҳо - худро санҷидан\n🧮 Формулаҳо - 100 формулаи муҳим\n📁 Маводҳои иловагӣ - китоб ва машқҳо\n❓ Саволҳои иловагӣ (AI) - савол диҳӣ, ҷавоб мегирӣ!\n\nАгар саволатон монд, ба муаллима нависед! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "grade_5":
        keyboard = [
            [InlineKeyboardButton("1. Ададҳои натуралӣ", callback_data="lesson_5_1")],
            [InlineKeyboardButton("2. Ҷамъ ва тарҳи ададҳои натуралӣ", callback_data="lesson_5_2")],
            [InlineKeyboardButton("3. Зарб ва тақсими ададҳои натуралӣ", callback_data="lesson_5_3")],
            [InlineKeyboardButton("4. Касрҳо", callback_data="lesson_5_4")],
            [InlineKeyboardButton("5. Ададҳои даҳӣ", callback_data="lesson_5_5")],
            [InlineKeyboardButton("6. Масоҳат ва ҳаҷм", callback_data="lesson_5_6")],
            [InlineKeyboardButton("⬅️ Ба синфҳо", callback_data="lessons")],
        ]
        await query.edit_message_text("📚 Синфи 5 - Мавзуъро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "lesson_5_1":
        new_points = add_points(uid, 5)
        await query.edit_message_text(f"📚 Дарси 1: Ададҳои натуралӣ\n\nАдадҳои натуралӣ - ададҳое ҳастанд, ки барои ҳисоб кардан истифода мешаванд:\n1, 2, 3, 4, 5, 6, 7, 8, 9, 10...\n\nМисол: 3 себ 🍎🍎🍎, 5 китоб 📚\n\n⭐ +5 балл! Балли ту: {new_points}")
    elif data.startswith("grade_"):
        grade = data.split("_")[1]
        new_points = add_points(uid, 5)
        await query.edit_message_text(f"📚 Синфи {grade} - Дарсҳо ба наздикӣ илова мешаванд!\n\n⭐ +5 балл барои дарс хондан! Балли ту: {new_points}")
    elif data.startswith("video_"):
        grade = data.split("_")[1]
        await query.edit_message_text(f"🎥 Синфи {grade} - Видеодарсҳо ба наздикӣ илова мешаванд!")

class KeepAliveHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")
    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()
    def log_message(self, format, *args):
        pass

def main():
    load_users()
    token = os.environ.get("BOT_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("hisob", hisob))
    app.add_handler(CommandHandler("count", hisob))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), KeepAliveHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
