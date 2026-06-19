from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
import json
from datetime import datetime

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app, origins=["*"])

DATA_DIR = "user_data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_PATH = os.path.join(DATA_DIR, "clicker.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            user_tag TEXT,
            user_name TEXT,
            balance FLOAT DEFAULT 0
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
        CREATE TABLE IF NOT EXISTS buildings (
            user_id TEXT,
            building_name TEXT,
            level INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, building_name)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS talents (
            user_id TEXT,
            talent_name TEXT,
            level INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, talent_name)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaderboard (
            user_id TEXT PRIMARY KEY,
            user_tag TEXT,
            user_name TEXT,
            balance FLOAT DEFAULT 0,
            click_power INTEGER DEFAULT 1
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ База данных создана")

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
            'click_power': {'level': 0}, 'auto_clicker': {'level': 0}, 'crit_chance': {'level': 0},
            'crit_damage': {'level': 0}, 'clicker_bot': {'level': 0}, 'click_multiplier': {'level': 0},
            'bonus_click': {'level': 0}, 'golden_click': {'level': 0}, 'master_bot': {'level': 0}, 'ultimate': {'level': 0}
        }
        buildings = {
            'house': {'level': 0}, 'office': {'level': 0}, 'factory': {'level': 0},
            'rocket': {'level': 0}, 'colony': {'level': 0}, 'galaxy': {'level': 0}
        }
        talents = {
            'brain_storm': {'level': 0}, 'energy_flow': {'level': 0}, 'iron_will': {'level': 0},
            'star_hour': {'level': 0}, 'infinity': {'level': 0}
        }
        
        if user:
            balance = user[0]
            cursor.execute('SELECT upgrade_name, level FROM upgrades WHERE user_id = ?', (user_id,))
            for name, level in cursor.fetchall():
                if name in upgrades: upgrades[name]['level'] = level
            cursor.execute('SELECT building_name, level FROM buildings WHERE user_id = ?', (user_id,))
            for name, level in cursor.fetchall():
                if name in buildings: buildings[name]['level'] = level
            cursor.execute('SELECT talent_name, level FROM talents WHERE user_id = ?', (user_id,))
            for name, level in cursor.fetchall():
                if name in talents: talents[name]['level'] = level
        else:
            balance = 0
            cursor.execute('INSERT INTO users (user_id, user_tag, user_name, balance) VALUES (?, ?, ?, ?)',
                          (user_id, user_tag, user_name, 0))
            for name in upgrades:
                cursor.execute('INSERT INTO upgrades (user_id, upgrade_name, level) VALUES (?, ?, ?)',
                              (user_id, name, 0))
            for name in buildings:
                cursor.execute('INSERT INTO buildings (user_id, building_name, level) VALUES (?, ?, ?)',
                              (user_id, name, 0))
            for name in talents:
                cursor.execute('INSERT INTO talents (user_id, talent_name, level) VALUES (?, ?, ?)',
                              (user_id, name, 0))
            conn.commit()
        
        conn.close()
        return jsonify({'success': True, 'balance': balance, 'upgrades': upgrades, 'buildings': buildings, 'talents': talents})
    except Exception as e:
        print(f"Load error: {e}")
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
        buildings = data.get('buildings', {})
        talents = data.get('talents', {})
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET balance = ? WHERE user_id = ?', (balance, user_id))
        
        for name, item in upgrades.items():
            cursor.execute('UPDATE upgrades SET level = ? WHERE user_id = ? AND upgrade_name = ?',
                          (item['level'], user_id, name))
        for name, item in buildings.items():
            cursor.execute('UPDATE buildings SET level = ? WHERE user_id = ? AND building_name = ?',
                          (item['level'], user_id, name))
        for name, item in talents.items():
            cursor.execute('UPDATE talents SET level = ? WHERE user_id = ? AND talent_name = ?',
                          (item['level'], user_id, name))
        
        click_power = 1
        if 'click_power' in upgrades:
            click_power += upgrades['click_power'].get('level', 0)
        if 'clicker_bot' in upgrades:
            click_power += upgrades['clicker_bot'].get('level', 0)
        if 'master_bot' in upgrades:
            click_power += upgrades['master_bot'].get('level', 0) * 5
        
        cursor.execute('''
            INSERT OR REPLACE INTO leaderboard (user_id, user_tag, user_name, balance, click_power)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, user_tag, user_name, balance, click_power))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Save error: {e}")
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
        print(f"Leaderboard error: {e}")
        return jsonify({'success': False, 'error': str(e), 'players': []})

if __name__ == '__main__':
    init_db()
    print("🚀 Сервер запущен на порту 5001")
    app.run(host='127.0.0.1', port=5001, debug=False)