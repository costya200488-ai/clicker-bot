import telebot

BOT_TOKEN = "8984957145:AAE9N0LZjAAALs_ObsOdQAdRpAq4aCXvkyI"

# ЭТУ ССЫЛКУ ТЫ ПОЛУЧИШЬ ИЗ ТУННЕЛЯ (lt --port 8000)
# Пример: GAME_URL = "https://soft-beers-tie.loca.lt"
GAME_URL = "https://soft-beers-tie.loca.lt"

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def start_command(message):
    keyboard = telebot.types.InlineKeyboardMarkup()
    btn = telebot.types.InlineKeyboardButton("🎮 ИГРАТЬ", web_app=telebot.types.WebAppInfo(url=GAME_URL))
    keyboard.add(btn)
    
    bot.send_message(
        message.chat.id,
        "🐹 *MELOTONIS CLICKER*\n\nНажми на кнопку, чтобы начать!",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

if __name__ == "__main__":
    print("🤖 Бот запущен!")
    bot.infinity_polling()
