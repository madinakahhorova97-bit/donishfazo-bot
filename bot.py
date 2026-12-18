import urllib.parse
import os
import json
import threading
import urllib.request
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

USERS_FILE = "users.json"
users = set()
users_names = {}
users_points = {}
users_last_daily = {}

FORMULAS = {
    "area": ["1. Квадрат: S = a x a","2. Росткунча: S = a x b","3. Секунча: S = (a x h) / 2","4. Параллелограмм: S = a x h","5. Ромб: S = (d1 x d2) / 2","6. Трапеция: S = (a+b) x h / 2","7. Доира: S = 3.14 x r x r","8. Сектор: S = (3.14 x r x r x a) / 360","9. Сатхи куб: S = 6 x a x a","10. Сатхи параллелепипед: S = 2x(ab+bc+ac)"],
    "perim": ["1. Квадрат: P = 4 x a","2. Росткунча: P = 2 x (a+b)","3. Секунча: P = a+b+c","4. Параллелограмм: P = 2x(a+b)","5. Ромб: P = 4 x a","6. Трапеция: P = a+b+c+d","7. Доира: C = 2 x 3.14 x r","8. Доира: C = 3.14 x d","9. Нимдоира: P = 3.14 x r + 2r","10. Бисёркунча: P = n x a"],
    "volume": ["1. Куб: V = a x a x a","2. Параллелепипед: V = a x b x c","3. Призма: V = Sасос x h","4. Пирамида: V = (Sасос x h) / 3","5. Силиндр: V = 3.14 x r x r x h","6. Конус: V = (3.14 x r x r x h) / 3","7. Кура: V = (4 x 3.14 x r x r x r) / 3","8. 1 л = 1 дм3","9. 1 м3 = 1000 л","10. 1 см3 = 1 мл"],
    "actions": ["1. a + 0 = a","2. a - 0 = a","3. a x 1 = a","4. a / 1 = a","5. a x 0 = 0","6. a + b = b + a","7. a x b = b x a","8. (a+b)+c = a+(b+c)","9. (a x b) x c = a x (b x c)","10. a x (b+c) = a x b + a x c"],
    "fraction": ["1. 1/2 + 1/2 = 1","2. a/b + c/b = (a+c)/b","3. a/b - c/b = (a-c)/b","4. a/b x c/d = (a x c)/(b x d)","5. a/b / c/d = a/b x d/c","6. 1/2 = 0,5","7. 1/4 = 0,25","8. 3/4 = 0,75","9. 1/10 = 0,1","10. Касри нодуруст: 5/3 = 1 2/3"],
    "percent": ["1. 1% = 1/100","2. 50% = 1/2","3. 25% = 1/4","4. 10% = 1/10","5. 100% = 1","6. Фоиз аз адад: 20% аз 100 = 20","7. Адад аз фоиз: 20 = 20% => 100","8. Зиёдшави: 100 + 10% = 110","9. Камшави: 100 - 10% = 90","10. Тахфиф: 200 - 10% = 180"],
    "speed": ["1. S = v x t","2. v = S / t","3. t = S / v","4. 1 км = 1000 м","5. 1 соат = 60 дак","6. 1 дак = 60 сония","7. 1 км/соат = 1000м / 3600с","8. Суръати миёна: v = Sумум / tумум","9. Суръати наздикшави: v1+v2","10. Суръати дуршави: v1+v2"],
    "average": ["1. Миёна: (a+b) / 2","2. Миёнаи 3 адад: (a+b+c) / 3","3. Миёна: сумма / шумораи ададхо","4. Миёнаи 2,4,6 = 4","5. Медиана - адади миёна","6. Мода - адади бештар такроршаванда","7. Диапазон: макс - мин","8. Сумма: a1+a2+...+an","9. 1+2+...+100 = 5050","10. 1+2+...+n = n x (n+1) / 2"],
    "triangle": ["1. Пифагор: a2 + b2 = c2","2. Секунчаи баробар: хама тарафхо баробар","3. Секунчаи баробарпахлу: 2 тараф баробар","4. Кунчхои секунча: 180","5. Кунчи рост: 90","6. Кунчи тез: < 90","7. Кунчи кунд: > 90","8. 1 градус = 60'","9. Гипотенуза - тарафи калонтарин","10. Катет - тарафи хурд"],
    "other": ["1. 1 м = 100 см","2. 1 км = 1000 м","3. 1 кг = 1000 г","4. 1 т = 1000 кг","5. 1 л = 1000 мл","6. 1 га = 10000 м2","7. 1 ар = 100 м2","8. 2x2=4, 3x3=9, 4x4=16, 5x5=25","9. 2x2x2=8, 3x3x3=27, 4x4x4=64","10. 10x10=100, 10x10x10=1000"],
}

def load_users():
    global users, users_names, users_points, users_last_daily
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for u in data:
                    users.add(u["id"])
                    users_names[u["id"]] = u["name"]
                    users_points[u["id"]] = u.get("points", 0)
                    users_last_daily[u["id"]] = u.get("last_daily", "")
        except:
            pass

def save_users():
    data = [{"id": uid, "name": users_names.get(uid, ""), "points": users_points.get(uid, 0), "last_daily": users_last_daily.get(uid, "")} for uid in users]
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_points(uid, points):
    users_points[uid] = users_points.get(uid, 0) + points
    save_users()
    return users_points[uid]

def main_menu():
    return [
        [InlineKeyboardButton("📚 Дарсхо", callback_data="lessons"),
         InlineKeyboardButton("🎥 Видеодарсхо", callback_data="videos")],
        [InlineKeyboardButton("📝 Тестхо", callback_data="tests"),
         InlineKeyboardButton("🧮 Формулахо", callback_data="formulas")],
        [InlineKeyboardButton("🏆 Рейтинг", callback_data="rating"),
         InlineKeyboardButton("💬 Чати хонандагон", callback_data="chat")],
        [InlineKeyboardButton("📁 Маводхои иловаги", callback_data="extra"),
         InlineKeyboardButton("🆘 Ёрдам", callback_data="help")],
        [InlineKeyboardButton("❓ Саволхои иловаги (AI)", callback_data="ai_info")],
    ]

def ask_gemini(question):
    try:
        q = question.strip().replace(" ", "").replace("чандмешавад?", "").replace("?", "")
        if q.replace("+","").replace("-","").replace("*","").replace("/","").replace(".","").isdigit() and len(q) > 0:
            result = eval(q)
            return f"{question} = {result} ✅\n\nМан инро худам хисоб кардам! 🧮"
    except:
        pass
    try:
        import google.generativeai as genai
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return "ERROR_NO_KEY"
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"Ту муаллими мехрубон ва донои точик хасти. Факат бо забони точикии содда, тоза ва дуруст чавоб дех. Савол: {question}"
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as e:
        print(f"Gemini хато: {e}")
        return "ERROR_AI"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    is_new = user.id not in users
    users.add(user.id)
    users_names[user.id] = user.first_name
    if user.id not in users_points:
        users_points[user.id] = 0
    today = str(date.today())
    daily_msg = ""
    if users_last_daily.get(user.id) != today:
        users_last_daily[user.id] = today
        new_points = add_points(user.id, 5)
        daily_msg = f"\n\n🎁 Бонуси рузона: +5 балл! Балли ту: {new_points} ⭐"
    save_users()
    await update.message.reply_text(f"Салом! Хуш омади ба Донишфазо! 🎉\n\nМан ёрдамчии ту дар математика хастам.\nДонишфазо — аввалин бот барои математикхои точик! 🇹🇯{daily_msg}")
    await update.message.reply_text("👇 Меню - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(main_menu()))

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    names = "\n".join([f"👤 {name}" for name in users_names.values()])
    if not names:
        names = "Хануз касе нест"
    await update.message.reply_text(f"📊 Омори Донишфазо:\n\n👥 Хамаги: {len(users)} нафар /start додаанд!\n\n{names}")

async def hisob(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"👥 Хозир дар боти ДонишФазо:\n\n🎉 {len(users)} нафар /start додаанд!")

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
        await update.message.reply_text("Хозир AI банд аст, 1 дакика баъд боз кушиш кун. 🙏\n\nАммо ту метавони саволхои оддиро пурси, масалан: 2+2")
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
    elif data == "rating":
        sorted_users = sorted(users_points.items(), key=lambda x: x[1], reverse=True)
        text = "🏆 РЕЙТИНГ - Бехтаринхо!\n\n"
        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        for i, (uid2, points) in enumerate(sorted_users[:10]):
            name = users_names.get(uid2, "Хонанда")
            medal = medals[i] if i < len(medals) else f"{i+1}."
            text += f"{medal} {name} — {points} балл\n"
        if not sorted_users:
            text += "Хануз касе балл нагирифтааст. Аввалин шав! 💪"
        my_points = users_points.get(uid, 0)
        text += f"\n⭐ Балли ту: {my_points}\n\n💡 Чи хел балл гирем?\n📝 Тест = +10\n📚 Дарс = +5\n❓ Савол ба AI = +2\n🎁 Хар руз = +5"
        keyboard = [[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "chat":
        keyboard = [
            [InlineKeyboardButton("💬 Ворид шудан ба Чат", url="https://t.me/donishfazo_chat")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("💬 Чати хонандагон\n\nДар ин чо хонандагон:\n✅ Савол медиханд\n✅ Якчоя масъала хал мекунанд\n✅ Натичахояшонро мефиристанд\n\nБа чат хамрох шав! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "ai_info":
        keyboard = [[InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("❓ Саволхои иловаги (AI)\n\nХар саволеро, ки дори - дар ин чо навишта равон кун! ✍️\n\nМасалан:\n• 2 + 2 чанд мешавад?\n• Теоремаи Пифагор чист?\n• Масохати секунчаро чи хел ёбем?\n\nМан хозир чавоб медихам! 🤖\nХар савол +2 балл! ⭐", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "lessons":
        keyboard = [[InlineKeyboardButton(f"Синфи {i}", callback_data=f"grade_{i}") for i in range(5, 8)],
                    [InlineKeyboardButton(f"Синфи {i}", callback_data=f"grade_{i}") for i in range(8, 12)],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("📚 Дарсхо - Синфро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "videos":
        keyboard = [[InlineKeyboardButton(f"Синфи {i}", callback_data=f"video_{i}") for i in range(5, 8)],
                    [InlineKeyboardButton(f"Синфи {i}", callback_data=f"video_{i}") for i in range(8, 12)],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("🎥 Видеодарсхо - Синфро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "tests":
        keyboard = [
            [InlineKeyboardButton("✅ 2 + 2 = 4", callback_data="test_correct"),
             InlineKeyboardButton("❌ 2 + 2 = 5", callback_data="test_wrong")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]
        ]
        await query.edit_message_text("📝 Тест - Саволи 1:\n\n2 + 2 = ?\n\nЧавоби дуруст +10 балл медихад! 🏆", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "test_correct":
        new_points = add_points(uid, 10)
        keyboard = [[InlineKeyboardButton("🏆 Рейтингро дидан", callback_data="rating")],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text(f"🎉 Офарин! Дуруст!\n\n+10 балл! Балли ту: {new_points}", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "test_wrong":
        keyboard = [[InlineKeyboardButton("🔄 Боз кушиш кун", callback_data="tests")],
                    [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")]]
        await query.edit_message_text("😅 Не, хато! Боз кушиш кун!", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "formulas":
        keyboard = [
            [InlineKeyboardButton("📐 Масохат (10)", callback_data="f_area")],
            [InlineKeyboardButton("📏 Периметр (10)", callback_data="f_perim")],
            [InlineKeyboardButton("🧊 Хачм (10)", callback_data="f_volume")],
            [InlineKeyboardButton("➕ Амалхо (10)", callback_data="f_actions")],
            [InlineKeyboardButton("🍕 Касрхо (10)", callback_data="f_fraction")],
            [InlineKeyboardButton("🔢 Фоиз (10)", callback_data="f_percent")],
            [InlineKeyboardButton("⚡ Суръат (10)", callback_data="f_speed")],
            [InlineKeyboardButton("📊 Миёна (10)", callback_data="f_average")],
            [InlineKeyboardButton("🔺 Секунча (10)", callback_data="f_triangle")],
            [InlineKeyboardButton("⭐ Дигар (10)", callback_data="f_other")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("🧮 100 ФОРМУЛА - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data.startswith("f_"):
        key = data[2:]
        names = {"area":"📐 Масохат", "perim":"📏 Периметр", "volume":"🧊 Хачм", "actions":"➕ Амалхо", "fraction":"🍕 Касрхо", "percent":"🔢 Фоиз", "speed":"⚡ Суръат", "average":"📊 Миёна", "triangle":"🔺 Секунча", "other":"⭐ Дигар"}
        text = f"{names.get(key,'Формулахо')}:\n\n" + "\n".join(FORMULAS.get(key, []))
        keyboard = [[InlineKeyboardButton("⬅️ Ба 100 формула", callback_data="formulas")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "extra":
        keyboard = [
            [InlineKeyboardButton("📖 Китобхо", callback_data="books")],
            [InlineKeyboardButton("📊 Чадвалхо", callback_data="tables")],
            [InlineKeyboardButton("✍️ Машкхои иловаги", callback_data="exercises")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("📁 Маводхои иловаги - Якеро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "books":
        await query.edit_message_text("📖 Китобхо ба наздики илова мешаванд!")
    elif data == "tables":
        await query.edit_message_text("📊 Чадвалхо:\n\n🔢 Чадвали зарб\n1x1=1, 2x2=4, 3x3=9, 4x4=16, 5x5=25")
    elif data == "exercises":
        await query.edit_message_text("✍️ Машкхои иловаги ба наздики илова мешаванд!")
    elif data == "help":
        keyboard = [
            [InlineKeyboardButton("✍️ Ба муаллима навиштан", url="https://t.me/mad1na_qahhorova")],
            [InlineKeyboardButton("⬅️ Ба меню", callback_data="back_menu")],
        ]
        await query.edit_message_text("🆘 Ёрдам:\n\n📚 Дарсхо - мавзуъхоро хондан\n🎥 Видеодарсхо - видео тамошо кардан\n📝 Тестхо - худро санчидан\n🧮 Формулахо - 100 формулаи мухим\n📁 Маводхои иловаги - китоб ва машқхо\n❓ Саволхои иловаги (AI) - савол дихи, чавоб мегири!\n\nАгар саволатон монд, ба муаллима нависед! 👇", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "grade_5":
        keyboard = [
            [InlineKeyboardButton("1. Ададхои натурали", callback_data="lesson_5_1")],
            [InlineKeyboardButton("2. Чамъ ва тарх", callback_data="lesson_5_2")],
            [InlineKeyboardButton("3. Зарб ва таксими", callback_data="lesson_5_3")],
            [InlineKeyboardButton("4. Касрхо", callback_data="lesson_5_4")],
            [InlineKeyboardButton("5. Ададхои дахи", callback_data="lesson_5_5")],
            [InlineKeyboardButton("6. Масохат ва хачм", callback_data="lesson_5_6")],
            [InlineKeyboardButton("⬅️ Ба синфхо", callback_data="lessons")],
        ]
        await query.edit_message_text("📚 Синфи 5 - Мавзуъро интихоб кун:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "lesson_5_1":
        new_points = add_points(uid, 5)
        await query.edit_message_text(f"📚 Дарси 1: Ададхои натурали\n\nАдадхои натурали - ададхое хастанд, ки барои хисоб кардан истифода мешаванд:\n1, 2, 3, 4, 5, 6, 7, 8, 9, 10...\n\nМисол: 3 себ 🍎🍎🍎, 5 китоб 📚\n\n⭐ +5 балл! Балли ту: {new_points}")
    elif data.startswith("grade_"):
        grade = data.split("_")[1]
        new_points = add_points(uid, 5)
        await query.edit_message_text(f"📚 Синфи {grade} - Дарсхо ба наздики илова мешаванд!\n\n⭐ +5 балл барои дарс хондан! Балли ту: {new_points}")
    elif data.startswith("video_"):
        grade = data.split("_")[1]
        await query.edit_message_text(f"🎥 Синфи {grade} - Видеодарсхо ба наздики илова мешаванд!")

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
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("hisob", hisob))
    app.add_handler(CommandHandler("count", hisob))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), KeepAliveHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    app.run_polling()

if __name__ == "__main__":
    main()
