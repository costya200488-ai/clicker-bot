from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
import json
import requests
from datetime import datetime

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app, origins=["*"])

DATA_DIR = "user_data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_PATH = os.path.join(DATA_DIR, "clicker.db")

# Telegram для бэкапов
BOT_TOKEN = "8984957145:AAE9N0LZjAAALs_ObsOdQAdRpAq4aCXvkyI"
ADMIN_ID = 7301267100

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            user_tag TEXT,
            user_name TEXT,
            balance INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS upgrades (
            user_id TEXT,
            upgrade_name TEXT,
            level INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, upgrade_name)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaderboard (
            user_id TEXT PRIMARY KEY,
            user_tag TEXT,
            user_name TEXT,
            balance INTEGER DEFAULT 0,
            click_power INTEGER DEFAULT 1
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ База данных создана")

def send_backup_to_admin(user_id, user_tag, user_name, balance, upgrades):
    try:
        save_data = {
            'user_id': user_id,
            'user_tag': user_tag,
            'user_name': user_name,
            'balance': balance,
            'upgrades': upgrades,
            'backup_at': datetime.now().isoformat()
        }
        
        filename = f"backup_{user_id}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
        
        with open(filename, 'rb') as f:
            files = {'document': f}
            data = {
                'chat_id': ADMIN_ID,
                'caption': f"💾 Бэкап\n👤 {user_tag or user_name}\n💰 {balance} монет",
                'parse_mode': 'Markdown'
            }
            requests.post(url, data=data, files=files)
        
        os.remove(filename)
    except Exception as e:
        print(f"Backup error: {e}")

@app.route('/')
def serve_game():
    return send_from_directory('.', 'index.html')

@app.route('/api/load', methods=['POST'])
def load_user_data():
    try:
        data = request.get_json()
        user_id = str(data.get('userId', 'anonymous'))
        user_tag = data.get('userTag')
        user_name = data.get('userName', 'Player')
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        
        upgrades = {
            'click_power': {'level': 0},
            'auto_clicker': {'level': 0},
            'crit_chance': {'level': 0},
            'crit_damage': {'level': 0},
            'clicker_bot': {'level': 0},
            'click_multiplier': {'level': 0},
            'bonus_click': {'level': 0},
            'golden_click': {'level': 0},
            'master_bot': {'level': 0},
            'ultimate': {'level': 0}
        }
        
        if user:
            balance = user[0]
            cursor.execute('SELECT upgrade_name, level FROM upgrades WHERE user_id = ?', (user_id,))
            for name, level in cursor.fetchall():
                if name in upgrades:
                    upgrades[name]['level'] = level
        else:
            balance = 0
            cursor.execute('INSERT INTO users (user_id, user_tag, user_name, balance) VALUES (?, ?, ?, ?)',
                          (user_id, user_tag, user_name, 0))
            for name in upgrades:
                cursor.execute('INSERT INTO upgrades (user_id, upgrade_name, level) VALUES (?, ?, ?)',
                              (user_id, name, 0))
            conn.commit()
        
        conn.close()
        return jsonify({'success': True, 'balance': balance, 'upgrades': upgrades})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/save', methods=['POST'])
def save_user_data():
    try:
        data = request.get_json()
        user_id = str(data.get('userId', 'anonymous'))
        user_tag = data.get('userTag')
        user_name = data.get('userName', 'Player')
        balance = data.get('balance', 0)
        upgrades = data.get('upgrades', {})
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET balance = ? WHERE user_id = ?', (balance, user_id))
        for name, upgrade in upgrades.items():
            cursor.execute('UPDATE upgrades SET level = ? WHERE user_id = ? AND upgrade_name = ?',
                          (upgrade['level'], user_id, name))
        
        click_power = 1
        if 'click_power' in upgrades:
            click_power += upgrades['click_power'].get('level', 0)
        
        cursor.execute('''
            INSERT OR REPLACE INTO leaderboard (user_id, user_tag, user_name, balance, click_power)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, user_tag, user_name, balance, click_power))
        
        conn.commit()
        conn.close()
        
        if balance > 0 and balance % 1000 < 50:
            send_backup_to_admin(user_id, user_tag, user_name, balance, upgrades)
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_tag, user_name, balance, click_power
            FROM leaderboard ORDER BY balance DESC LIMIT 20
        ''')
        players = []
        for user_tag, user_name, balance, click_power in cursor.fetchall():
            players.append({
                'name': f"@{user_tag}" if user_tag else user_name,
                'balance': balance,
                'clickPower': click_power,
                'avatar': '🐹'
            })
        conn.close()
        return jsonify({'success': True, 'players': players})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'players': []})

if __name__ == '__main__':
    init_db()
    print("🚀 Сервер запущен на порту 5001")
    app.run(host='0.0.0.0', port=5001, debug=True)