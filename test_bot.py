cat > ~/clicker-bot/test_bot.py <<'EOF'
import telebot

bot = telebot.TeleBot("8984957145:AAE9N0LZjAAALs_ObsOdQAdRpAq4aCXvkyI")

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Бот работает!")

print("🤖 Тестовый бот запущен")
bot.infinity_polling()
EOF