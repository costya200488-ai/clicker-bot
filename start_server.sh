#!/bin/bash
cd /root/clicker-bot
screen -S server -dm python3 server.py
screen -S bot -dm python3 webapp_bot.py
echo "✅ Сервер и бот запущены"