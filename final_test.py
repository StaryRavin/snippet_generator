#!/usr/bin/env python3
"""
Финальный тест программы с полной функциональностью
"""

import os
from snippet_generator import SnippetGenerator

def test_full_functionality():
    """Тестируем полную функциональность программы"""
    print("=== ФИНАЛЬНЫЙ ТЕСТ ПРОГРАММЫ ===")
    
    # Читаем локальный HTML файл
    html_file = "test_russian_doc.html"
    if not os.path.exists(html_file):
        print(f"Файл {html_file} не найден")
        return
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Создаем генератор (с API ключом)
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("OPENAI_API_KEY не установлен, используем тестовый режим")
        generator = SnippetGenerator("dummy-key")
        test_mode = True
    else:
        generator = SnippetGenerator(api_key)
        test_mode = False
    
    # Парсим HTML
    print("Парсим HTML...")
    paragraphs = generator.parse_html(html_content)
    print(f"Найдено {len(paragraphs)} абзацев")
    
    # Тестируем различные запросы
    test_queries = [
        "установка Python программирование",
        "настройка базы данных PostgreSQL",
        "создание веб-сайта Django",
        "работа с файлами автоматизация"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"ТЕСТ ЗАПРОСА: '{query}'")
        print('='*60)
        
        # Извлекаем ключевые слова
        keywords = generator.extract_keywords(query)
        print(f"Ключевые слова: {keywords}")
        
        # Находим релевантные абзацы
        relevant = generator.find_relevant_paragraphs(paragraphs, keywords)
        print(f"Найдено {len(relevant)} релевантных абзацев")
        
        if relevant:
            print("\nРелевантные абзацы:")
            for i, paragraph in enumerate(relevant[:3], 1):  # Показываем первые 3
                print(f"  {i}. {paragraph[:150]}...")
            
            if not test_mode:
                print("\nАнализируем релевантность через OpenAI...")
                best_paragraph, reasoning, relevance_score = generator.get_most_relevant_paragraph(relevant, query)
                print(f"Ризонинг: {reasoning}")
                print(f"Релевантность: {relevance_score:.2f}")
                
                print("\nГенерируем сниппет...")
                snippet = generator.generate_snippet(best_paragraph, query)
                print(f"Сниппет: {snippet}")
                
                print("\nОцениваем качество...")
                quality = generator.assess_snippet_quality(snippet, best_paragraph, query)
                print(f"Фактологическая точность: {quality.factual_accuracy:.2f}")
                print(f"Релевантность интента: {quality.intent_relevance:.2f}")
                print(f"Общая оценка качества: {quality.overall_quality:.2f}")
        else:
            print("Релевантные абзацы не найдены")

if __name__ == "__main__":
    test_full_functionality()
