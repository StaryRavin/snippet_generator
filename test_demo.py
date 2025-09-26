#!/usr/bin/env python3
"""
Демонстрационный скрипт для тестирования функций без OpenAI API
"""

import requests
from bs4 import BeautifulSoup
import re
from snippet_generator import SnippetGenerator

def test_html_parsing():
    """Тестируем парсинг HTML без OpenAI API"""
    print("=== ТЕСТ ПАРСИНГА HTML ===")
    
    # Тестовый URL
    url = "https://python.org/about/"
    
    try:
        # Загружаем документ
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Создаем генератор (без API ключа)
        generator = SnippetGenerator("dummy-key")
        
        # Парсим HTML
        paragraphs = generator.parse_html(response.text)
        print(f"Найдено {len(paragraphs)} абзацев")
        
        # Показываем первые 3 абзаца
        for i, paragraph in enumerate(paragraphs[:3]):
            print(f"\nАбзац {i+1} ({len(paragraph)} символов):")
            print(paragraph[:200] + "..." if len(paragraph) > 200 else paragraph)
        
        # Тестируем извлечение ключевых слов
        query = "что такое Python программирование"
        keywords = generator.extract_keywords(query)
        print(f"\nЗапрос: '{query}'")
        print(f"Ключевые слова: {keywords}")
        
        # Тестируем поиск релевантных абзацев
        relevant = generator.find_relevant_paragraphs(paragraphs, keywords)
        print(f"Найдено {len(relevant)} релевантных абзацев")
        
        if relevant:
            print(f"\nПервый релевантный абзац:")
            print(relevant[0][:300] + "..." if len(relevant[0]) > 300 else relevant[0])
        
    except Exception as e:
        print(f"Ошибка: {e}")

def test_keyword_extraction():
    """Тестируем извлечение ключевых слов"""
    print("\n=== ТЕСТ ИЗВЛЕЧЕНИЯ КЛЮЧЕВЫХ СЛОВ ===")
    
    generator = SnippetGenerator("dummy-key")
    
    test_queries = [
        "как установить Python на Windows",
        "что такое Docker контейнеры",
        "создание веб-сайта с помощью HTML",
        "настройка базы данных PostgreSQL",
        "программирование на JavaScript для начинающих"
    ]
    
    for query in test_queries:
        keywords = generator.extract_keywords(query)
        print(f"'{query}' -> {keywords}")

if __name__ == "__main__":
    test_keyword_extraction()
    test_html_parsing()
