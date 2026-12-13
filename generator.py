import sqlite3
import random

DB_NAME = 'markov.db'
MAX_PREFIX_LEN = 13

def get_next_char(cursor, prefix):
    cursor.execute('SELECT next_char, count FROM frequencies WHERE prefix = ?', (prefix,))
    results = cursor.fetchall()
    
    if not results:
        return None
    
    chars = []
    weights = []
    for char, count in results:
        chars.append(char)
        weights.append(count)
        
    chosen_char = random.choices(chars, weights=weights, k=1)[0]
    return chosen_char

def generate_text(seed_text, length_to_generate):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    current_text = seed_text.lower()
    generated = ""
    
    for _ in range(length_to_generate):
        next_char = None
        
        for prefix_len in range(min(MAX_PREFIX_LEN, len(current_text)), 0, -1):
            prefix = current_text[-prefix_len:]
            next_char = get_next_char(cursor, prefix)
            if next_char is not None:
                break
        
        if next_char is None:
            next_char = ' '
            
        generated += next_char
        current_text += next_char
        
    conn.close()
    return generated

def main():
    print("=== Генератор текста на цепях Маркова ===")
    seed = input("Введите начало текста (например, 'россия'): ")
    
    if not seed.endswith(' '):
        seed_gen = seed + ' '
    else:
        seed_gen = seed
        
    try:
        length = int(input("Сколько символов сгенерировать? (например, 200): "))
    except ValueError:
        length = 200
        
    print("\nГенерация...\n")
    result = generate_text(seed_gen, length)
    
    print(f"Продолжение: {result}")
    print("\nПолный текст:")
    print(seed_gen + result)

if __name__ == '__main__':
    main()
    