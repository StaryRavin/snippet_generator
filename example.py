#!/usr/bin/env python3
"""
Пример использования генератора сниппетов
"""

import os
from snippet_generator import SnippetGenerator

def main():
    # Проверяем наличие API ключа
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Ошибка: Установите переменную окружения OPENAI_API_KEY")
        return
    
    # Создаем генератор
    generator = SnippetGenerator(api_key)
    
    # Примеры запросов
    examples = [
        ("как установить Python", "https://python.org/downloads/"),
        ("что такое Docker", "https://docs.docker.com/get-started/overview/"),
        ("создание веб-сайта", "https://developer.mozilla.org/ru/docs/Learn/Getting_started_with_the_web")
    ]
    
    for query, url in examples:
        print(f"\n{'='*60}")
        print(f"Запрос: {query}")
        print(f"URL: {url}")
        print('='*60)
        
        try:
            result = generator.generate_snippet_for_query(query, url)
            
            print(f"\nРизонинг: {result.reasoning}")
            print(f"Релевантность: {result.relevance_score:.2f}")
            print(f"\nСНИППЕТ:")
            print("-" * 40)
            print(result.snippet)
            print("-" * 40)
            
        except Exception as e:
            print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()
