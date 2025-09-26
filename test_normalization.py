#!/usr/bin/env python3
"""
Тест нормализации русских слов
"""

from snippet_generator import SnippetGenerator

def test_normalization():
    """Тестируем нормализацию слов"""
    print("=== ТЕСТ НОРМАЛИЗАЦИИ РУССКИХ СЛОВ ===")
    
    # Создаем генератор (без API ключа)
    generator = SnippetGenerator("dummy-key")
    
    # Тестовые слова для нормализации
    test_words = [
        "программирования",  # должно стать "программирование"
        "установки",         # должно стать "установка"
        "настройки",         # должно стать "настройка"
        "создания",          # должно стать "создание"
        "работает",          # должно стать "работать"
        "работают",          # должно стать "работать"
        "лучший",            # должно стать "хороший"
        "лучше",             # должно стать "хороший"
        "python",            # английское слово
        "язык",              # неизменяемое слово
    ]
    
    print("Тестирование нормализации слов:")
    for word in test_words:
        normalized = generator.normalize_word(word)
        print(f"  '{word}' -> '{normalized}'")
    
    # Тестируем извлечение ключевых слов
    print("\n=== ТЕСТ ИЗВЛЕЧЕНИЯ КЛЮЧЕВЫХ СЛОВ ===")
    
    test_queries = [
        "как установить Python программирование",
        "настройка базы данных PostgreSQL",
        "создание веб-сайта с помощью HTML",
        "лучшие способы программирования на Python",
        "работа с базами данных",
    ]
    
    for query in test_queries:
        keywords = generator.extract_keywords(query)
        print(f"'{query}' -> {keywords}")
    
    # Тестируем поиск в тексте
    print("\n=== ТЕСТ ПОИСКА В ТЕКСТЕ ===")
    
    test_paragraphs = [
        "Python - это высокоуровневый язык программирования общего назначения.",
        "Для установки Python необходимо скачать дистрибутив с официального сайта.",
        "Настройка базы данных PostgreSQL требует определенных знаний.",
        "Создание веб-сайта включает в себя множество этапов разработки.",
        "Программирование на Python очень популярно среди разработчиков.",
    ]
    
    test_keywords = ["программирование", "установка", "настройка", "создание"]
    
    print(f"Ключевые слова: {test_keywords}")
    print("Релевантные абзацы:")
    
    relevant = generator.find_relevant_paragraphs(test_paragraphs, test_keywords)
    for i, paragraph in enumerate(relevant, 1):
        print(f"  {i}. {paragraph}")

if __name__ == "__main__":
    test_normalization()
