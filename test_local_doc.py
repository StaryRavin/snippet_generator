#!/usr/bin/env python3
"""
Тест программы с локальным HTML документом
"""

import os
from snippet_generator import SnippetGenerator

def test_with_local_document():
    """Тестируем программу с локальным HTML документом"""
    print("=== ТЕСТ С ЛОКАЛЬНЫМ ДОКУМЕНТОМ ===")
    
    # Читаем локальный HTML файл
    html_file = "test_russian_doc.html"
    if not os.path.exists(html_file):
        print(f"Файл {html_file} не найден")
        return
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Создаем генератор (без API ключа для тестирования)
    generator = SnippetGenerator("dummy-key")
    
    # Парсим HTML
    print("Парсим HTML...")
    paragraphs = generator.parse_html(html_content)
    print(f"Найдено {len(paragraphs)} абзацев")
    
    # Показываем первые несколько абзацев
    for i, paragraph in enumerate(paragraphs[:3]):
        print(f"\nАбзац {i+1}: {paragraph[:100]}...")
    
    # Тестируем извлечение ключевых слов
    test_queries = [
        "установка Python программирование",
        "настройка базы данных",
        "создание веб-сайта",
        "работа с файлами"
    ]
    
    for query in test_queries:
        print(f"\n--- Запрос: '{query}' ---")
        keywords = generator.extract_keywords(query)
        print(f"Ключевые слова: {keywords}")
        
        # Находим релевантные абзацы
        relevant = generator.find_relevant_paragraphs(paragraphs, keywords)
        print(f"Найдено {len(relevant)} релевантных абзацев")
        
        if relevant:
            print("Первый релевантный абзац:")
            print(f"  {relevant[0][:200]}...")

if __name__ == "__main__":
    test_with_local_document()
