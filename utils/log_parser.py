import re
import os  # Bu satırı eklemelisin
from collections import Counter

def parse_log_line(line):
    # Örnek Log Formatı: [2026-02-22 14:15:02] [ERROR] Mesaj
    # Bu regex (düzenli ifade) satırı parçalara ayırır
    regex = r"\[(?P<date>.*?)\] \[(?P<level>.*?)\] (?P<message>.*)"
    
    match = re.search(regex, line)
    if match:
        return match.groupdict()
    return None

def get_errors_from_file(file_path):
    errors = []
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            parsed = parse_log_line(line)
            if parsed and parsed['level'] == 'ERROR':
                errors.append(parsed)
    return errors


def get_error_stats(file_path):
    if not os.path.exists(file_path):
        return {}
    
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    
    # Hata mesajlarının içindeki anahtar kelimeleri sayalım (Örn: Database, Memory, Auth)
    categories = []
    for line in lines:
        if "[ERROR]" in line:
            if "Database" in line: categories.append("Database")
            elif "Memory" in line: categories.append("Memory")
            elif "Auth" in line: categories.append("Authentication")
            else: categories.append("Diğer")
            
    return dict(Counter(categories))