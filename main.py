import os
import sqlite3
import re
import json

DATA_DIR = 'data/extracted_text'
DB_NAME = 'markov.db'
MAX_PREFIX_LEN = 13
ALLOWED_CHARS = set('абвгдеёжзийклмнопрстуфхцчшщъыьэюя., !?')

def clean_text(line):
    try:
        data = json.loads(line)
        text = data.get("text", "")
    except json.JSONDecodeError:
        text = line
        
    text = text.lower()
    text = text.replace('\n', ' ')
    cleaned = ''.join(c for c in text if c in ALLOWED_CHARS)
    cleaned = re.sub(r' +', ' ', cleaned)
    return cleaned

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS frequencies (
            prefix TEXT,
            next_char TEXT,
            count INTEGER,
            PRIMARY KEY (prefix, next_char)
        )
    ''')
    conn.commit()
    return conn

def process_text(conn, text):
    if not text:
        return
    cursor = conn.cursor()
    for prefix_len in range(1, MAX_PREFIX_LEN + 1):
        freq_dict = {}
        for i in range(len(text) - prefix_len):
            prefix = text[i : i + prefix_len]
            next_char = text[i + prefix_len]
            
            if prefix.startswith(' '):
                continue
                
            key = (prefix, next_char)
            freq_dict[key] = freq_dict.get(key, 0) + 1
        
        for (prefix, next_char), count in freq_dict.items():
            cursor.execute('''
                INSERT INTO frequencies (prefix, next_char, count) 
                VALUES (?, ?, ?)
                ON CONFLICT(prefix, next_char) DO UPDATE SET count = count + excluded.count
            ''', (prefix, next_char, count))
        conn.commit()

def main():
    if not os.path.exists(DATA_DIR):
        print(f"Ошибка: Папка {DATA_DIR} не найдена.")
        return

    print("Удаляем старую базу, если она есть...")
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = init_db()
    all_files = []
    for root, _, files in os.walk(DATA_DIR):
        for file in files:
            if file.startswith('wiki_'):
                all_files.append(os.path.join(root, file))
    
    total_files = len(all_files)
    print(f"Найдено файлов: {total_files}. Начинаем обработку (это может занять много времени)...")
    
    for index, file_path in enumerate(all_files, 1):
        print(f"[{index}/{total_files}] Обработка файла: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                cleaned_content = clean_text(line)
                process_text(conn, cleaned_content)

    conn.close()
    print("Готово! База данных с частотами создана.")

if __name__ == '__main__':
    main()
