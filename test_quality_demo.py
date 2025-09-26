#!/usr/bin/env python3
"""
Демонстрационный скрипт для тестирования системы оценки качества
"""

import requests
from bs4 import BeautifulSoup
import re
from snippet_generator import SnippetGenerator, QualityAssessment

def test_quality_assessment_without_api():
    """Тестируем структуру оценки качества без OpenAI API"""
    print("=== ТЕСТ СИСТЕМЫ ОЦЕНКИ КАЧЕСТВА ===")
    
    # Создаем тестовую оценку качества
    test_assessment = QualityAssessment(
        factual_accuracy=0.85,
        factual_reasoning="Большая часть информации из сниппета соответствует исходному тексту, есть незначительные изменения в формулировках",
        intent_relevance=0.90,
        intent_reasoning="Сниппет четко показывает, что документ содержит решение пользовательской задачи",
        overall_quality=0.87
    )
    
    print("Тестовая оценка качества:")
    print(f"Фактологическая точность: {test_assessment.factual_accuracy:.2f}")
    print(f"  Объяснение: {test_assessment.factual_reasoning}")
    print(f"Релевантность интента: {test_assessment.intent_relevance:.2f}")
    print(f"  Объяснение: {test_assessment.intent_reasoning}")
    print(f"Общая оценка качества: {test_assessment.overall_quality:.2f}")
    
    # Тестируем промты для оценки качества
    print("\n=== ТЕСТ ПРОМТОВ ДЛЯ ОЦЕНКИ КАЧЕСТВА ===")
    
    # Тестовые данные
    test_paragraph = """
    Python - это высокоуровневый язык программирования общего назначения. 
    Он был создан Гвидо ван Россумом и впервые выпущен в 1991 году. 
    Python поддерживает несколько парадигм программирования, включая процедурное, 
    объектно-ориентированное и функциональное программирование.
    """
    
    test_snippet = "Python - высокоуровневый язык программирования, созданный Гвидо ван Россумом в 1991 году."
    test_query = "что такое Python"
    
    # Создаем генератор (без API ключа)
    generator = SnippetGenerator("dummy-key")
    
    print(f"Исходный абзац: {test_paragraph.strip()}")
    print(f"Тестовый сниппет: {test_snippet}")
    print(f"Запрос: {test_query}")
    
    # Показываем, как будут выглядеть промты
    print("\n--- Промт для фактологической точности ---")
    factual_prompt = f"""
Ты эксперт по проверке фактологической точности текстов. Твоя задача - проверить, содержится ли информация из сниппета в исходном абзаце.

Исходный абзац из документа:
"{test_paragraph.strip()}"

Сгенерированный сниппет:
"{test_snippet}"

Инструкции:
1. Проверь, что вся ключевая информация из сниппета присутствует в исходном абзаце
2. Учти, что сниппет может быть сокращенной версией, но не должен содержать выдуманной информации
3. Оцени фактологическую точность по шкале от 0.0 до 1.0

Формат ответа:
Оценка: [число от 0.0 до 1.0]
Объяснение: [краткое объяснение оценки]
"""
    print(factual_prompt[:500] + "...")
    
    print("\n--- Промт для релевантности интента ---")
    intent_prompt = f"""
Ты эксперт по анализу релевантности контента. Твоя задача - оценить, насколько хорошо сниппет отвечает на пользовательский запрос.

Пользовательский запрос: "{test_query}"

Сниппет: "{test_snippet}"

Инструкции:
1. Оцени, понятно ли по сниппету, что документ содержит решение пользовательской задачи
2. Сниппет не обязан полностью решать задачу, но должен давать четкое понимание релевантности
3. Оцени релевантность по шкале от 0.0 до 1.0

Формат ответа:
Оценка: [число от 0.0 до 1.0]
Объяснение: [краткое объяснение оценки]
"""
    print(intent_prompt[:500] + "...")

def test_quality_metrics():
    """Тестируем метрики качества"""
    print("\n=== ТЕСТ МЕТРИК КАЧЕСТВА ===")
    
    # Тестовые сценарии
    scenarios = [
        {
            "name": "Отличное качество",
            "factual": 0.95,
            "intent": 0.90,
            "expected_overall": 0.93
        },
        {
            "name": "Хорошее качество",
            "factual": 0.80,
            "intent": 0.85,
            "expected_overall": 0.82
        },
        {
            "name": "Среднее качество",
            "factual": 0.60,
            "intent": 0.70,
            "expected_overall": 0.64
        },
        {
            "name": "Плохое качество",
            "factual": 0.30,
            "intent": 0.40,
            "expected_overall": 0.34
        }
    ]
    
    for scenario in scenarios:
        # Вычисляем общую оценку (60% фактологическая точность + 40% релевантность интента)
        overall = scenario["factual"] * 0.6 + scenario["intent"] * 0.4
        
        print(f"\n{scenario['name']}:")
        print(f"  Фактологическая точность: {scenario['factual']:.2f}")
        print(f"  Релевантность интента: {scenario['intent']:.2f}")
        print(f"  Общая оценка: {overall:.2f}")
        print(f"  Ожидаемая оценка: {scenario['expected_overall']:.2f}")
        print(f"  Совпадение: {'✓' if abs(overall - scenario['expected_overall']) < 0.01 else '✗'}")

if __name__ == "__main__":
    test_quality_assessment_without_api()
    test_quality_metrics()
