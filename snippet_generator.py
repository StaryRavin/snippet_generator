#!/usr/bin/env python3
"""
Программа для генерации сниппетов из веб-документов
Аналог сниппетов в поисковых системах Яндекс/Google
"""

import argparse
import re
import sys
import os
import json
from typing import List, Dict, Tuple
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import openai
from dataclasses import dataclass
from pydantic import BaseModel, Field
# import pymorphy2  # Временно отключено из-за проблем совместимости


class ParagraphSelection(BaseModel):
    """Structured output для выбора релевантного абзаца"""
    number: int = Field(..., ge=1, description="Номер выбранного абзаца")
    reasoning: str


class QualityScore(BaseModel):
    """Structured output для оценки качества"""
    result: float = Field(..., ge=0.0, le=1.0, description="Оценка от 0.0 до 1.0")
    reasoning: str


@dataclass
class QualityAssessment:
    """Оценка качества сниппета"""
    factual_accuracy: float  # Фактологическая точность (0.0-1.0)
    factual_reasoning: str   # Объяснение фактологической оценки
    intent_relevance: float  # Релевантность интента (0.0-1.0)
    intent_reasoning: str    # Объяснение релевантности интента
    overall_quality: float   # Общая оценка качества (0.0-1.0)


@dataclass
class SnippetResult:
    """Результат генерации сниппета"""
    reasoning: str
    snippet: str
    relevance_score: float
    quality_assessment: QualityAssessment = None


class SnippetGenerator:
    """Основной класс для генерации сниппетов"""
    
    def __init__(self, openai_api_key: str):
        """Инициализация с API ключом OpenAI"""
        self.openai_client = openai.OpenAI(api_key=openai_api_key)
        self.paragraph_selection_model = "gpt-4o-mini"
        self.quality_assessment_model = "gpt-4o-mini"
        
        # Простая нормализация на основе правил (вместо pymorphy2)
        self.morph = None  # Отключено из-за проблем совместимости
        print("Используется простая нормализация на основе правил")
        
        # Русские предлоги и союзы для фильтрации
        self.stop_words = {
            'и', 'в', 'во', 'не', 'что', 'он', 'на', 'я', 'с', 'со', 'как', 'а', 'то', 'все', 'она', 'так', 'его', 'но', 'да', 'ты', 'к', 'у', 'же', 'вы', 'за', 'бы', 'по', 'только', 'ее', 'мне', 'было', 'вот', 'от', 'меня', 'еще', 'нет', 'о', 'из', 'ему', 'теперь', 'когда', 'даже', 'ну', 'вдруг', 'ли', 'если', 'уже', 'или', 'ни', 'быть', 'был', 'него', 'до', 'вас', 'нибудь', 'опять', 'уж', 'вам', 'ведь', 'там', 'потом', 'себя', 'ничего', 'ей', 'может', 'они', 'тут', 'где', 'есть', 'надо', 'ней', 'для', 'мы', 'тебя', 'их', 'чем', 'была', 'сам', 'чтоб', 'без', 'будто', 'чего', 'раз', 'тоже', 'себе', 'под', 'будет', 'ж', 'тогда', 'кто', 'этот', 'того', 'потому', 'этого', 'какой', 'совсем', 'ним', 'здесь', 'этом', 'один', 'почти', 'мой', 'тем', 'чтобы', 'нее', 'сейчас', 'были', 'куда', 'зачем', 'всех', 'никогда', 'можно', 'при', 'наконец', 'два', 'об', 'другой', 'хоть', 'после', 'над', 'больше', 'тот', 'через', 'эти', 'нас', 'про', 'всего', 'них', 'какая', 'много', 'разве', 'три', 'эту', 'моя', 'впрочем', 'хорошо', 'свою', 'этой', 'перед', 'иногда', 'лучше', 'чуть', 'том', 'нельзя', 'такой', 'им', 'более', 'всегда', 'конечно', 'всю', 'между'
        }
    
    def download_document(self, url: str) -> str:
        """Загрузка HTML документа по URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            raise Exception(f"Ошибка загрузки документа: {e}")
    
    def parse_html(self, html_content: str) -> List[str]:
        """Парсинг HTML и извлечение текстовых абзацев"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Удаляем скрипты и стили
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Извлекаем текст из различных элементов
        paragraphs = []
        
        # Ищем абзацы в различных тегах
        for tag in soup.find_all(['p', 'div', 'article', 'section', 'main', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            text = tag.get_text(strip=True)
            if text and len(text) > 50:  # Минимальная длина абзаца
                paragraphs.append(text)
        
        # Если не нашли абзацы, берем весь текст
        if not paragraphs:
            text = soup.get_text()
            # Разбиваем на абзацы по переносам строк
            paragraphs = [p.strip() for p in text.split('\n') if p.strip() and len(p.strip()) > 50]
        
        return paragraphs
    
    def normalize_word(self, word: str) -> str:
        """Простая нормализация слова на основе правил"""
        word = word.lower()
        
        # Простые правила нормализации для русских слов
        normalization_rules = {
            # Существительные (родительный падеж -> именительный)
            'программирования': 'программирование',
            'установки': 'установка',
            'настройки': 'настройка',
            'создания': 'создание',
            'разработки': 'разработка',
            'конфигурации': 'конфигурация',
            'инсталляции': 'инсталляция',
            'базы': 'база',
            'данных': 'данные',
            'файлов': 'файл',
            'папок': 'папка',
            'программ': 'программа',
            'приложений': 'приложение',
            'систем': 'система',
            'серверов': 'сервер',
            'клиентов': 'клиент',
            'пользователей': 'пользователь',
            'администраторов': 'администратор',
            'разработчиков': 'разработчик',
            'программистов': 'программист',
            
            # Глаголы (настоящее время -> инфинитив)
            'работает': 'работать',
            'работают': 'работать',
            'устанавливает': 'устанавливать',
            'устанавливают': 'устанавливать',
            'настраивает': 'настраивать',
            'настраивают': 'настраивать',
            'создает': 'создавать',
            'создают': 'создавать',
            'разрабатывает': 'разрабатывать',
            'разрабатывают': 'разрабатывать',
            'программирует': 'программировать',
            'программируют': 'программировать',
            'использует': 'использовать',
            'используют': 'использовать',
            'применяет': 'применять',
            'применяют': 'применять',
            
            # Прилагательные (сравнительная степень -> положительная)
            'лучший': 'хороший',
            'лучше': 'хороший',
            'лучших': 'хороший',
            'худший': 'плохой',
            'хуже': 'плохой',
            'худших': 'плохой',
            'больший': 'большой',
            'больше': 'большой',
            'больших': 'большой',
            'меньший': 'маленький',
            'меньше': 'маленький',
            'меньших': 'маленький',
        }
        
        return normalization_rules.get(word, word)
    
    def _parse_old_format(self, result: str) -> Tuple[float, str]:
        """Парсинг старого формата ответа (fallback)"""
        lines = result.split('\n')
        score = 0.5  # Значение по умолчанию
        explanation = "Не удалось распарсить оценку"
        
        for line in lines:
            if line.startswith('Оценка:') or line.startswith('оценка:'):
                try:
                    score = float(line.split(':')[1].strip())
                    score = max(0.0, min(1.0, score))  # Ограничиваем диапазон
                    break
                except (ValueError, IndexError):
                    continue
            elif line.startswith('Объяснение:') or line.startswith('объяснение:'):
                explanation = line.split(':', 1)[1].strip()
        
        return score, explanation
    
    def extract_keywords(self, query: str) -> List[str]:
        """Извлечение ключевых слов из запроса (исключая предлоги и союзы)"""
        # Очищаем запрос от знаков препинания и приводим к нижнему регистру
        words = re.findall(r'\b[а-яё]+\b', query.lower())
        
        # Нормализуем слова и фильтруем стоп-слова
        keywords = []
        for word in words:
            if len(word) > 2:
                normalized = self.normalize_word(word)
                if normalized not in self.stop_words:
                    keywords.append(normalized)
        
        return keywords
    
    def find_relevant_paragraphs(self, paragraphs: List[str], keywords: List[str]) -> List[str]:
        """Поиск абзацев, содержащих ключевые слова"""
        relevant_paragraphs = []
        
        for paragraph in paragraphs:
            # Извлекаем слова из абзаца и нормализуем их
            paragraph_words = re.findall(r'\b[а-яё]+\b', paragraph.lower())
            normalized_paragraph_words = [self.normalize_word(word) for word in paragraph_words]
            
            # Проверяем, содержит ли абзац хотя бы одно ключевое слово
            if any(keyword in normalized_paragraph_words for keyword in keywords):
                relevant_paragraphs.append(paragraph)
        
        return relevant_paragraphs
    
    def get_most_relevant_paragraph(self, paragraphs: List[str], query: str) -> Tuple[str, str, float]:
        """Поиск самого релевантного абзаца через OpenAI API"""
        if not paragraphs:
            return "", "Не найдено релевантных абзацев", 0.0
        
        # Если абзац только один, возвращаем его
        if len(paragraphs) == 1:
            return paragraphs[0], "Найден только один релевантный абзац", 0.8
        
        # Создаем промт для анализа релевантности
        prompt = f"""
Ты эксперт по анализу релевантности текста. Твоя задача - найти самый релевантный абзац для пользовательского запроса.

Пользовательский запрос: "{query}"

Абзацы для анализа:
"""
        
        for i, paragraph in enumerate(paragraphs[:10]):  # Ограничиваем количество абзацев
            prompt += f"\n{i+1}. {paragraph[:500]}..."  # Ограничиваем длину абзаца
        
        prompt += """

Инструкции:
1. Выбери абзац, который лучше всего отвечает на запрос пользователя
2. Абзац должен содержать информацию, которая поможет пользователю понять, что в документе есть решение его задачи
3. Абзац не обязан полностью решать задачу, но должен давать четкое понимание релевантности
4. Верни только номер самого релевантного абзаца (1, 2, 3, и т.д.)
5. Затем объясни свой выбор в 1-2 предложениях

ТРЕБОВАНИЕ К ФОРМАТУ ОТВЕТА:
Верни ответ ТОЛЬКО в формате JSON с двумя полями:
{{
    "number": [номер абзаца от 1 до {len(paragraphs)}],
    "reasoning": "[краткое объяснение выбора]"
}}

Важно: Ответ должен быть валидным JSON без дополнительного текста.
"""
        
        try:
            response = self.openai_client.responses.parse(
                model=self.paragraph_selection_model,
                input=[
                    {
                        "role": "system",
                        "content": "Ты эксперт по анализу релевантности текста. Отвечай кратко и по делу."
                    },
                    {"role": "user", "content": prompt}
                ],
                text_format=ParagraphSelection,
            )

            structured: ParagraphSelection = response.output_parsed
            number = structured.number
            explanation = structured.reasoning

            if number < 1 or number > len(paragraphs):
                number = 1
                explanation = "Неверный номер абзаца, выбран первый абзац"

            selected_paragraph = paragraphs[number - 1]
            relevance_score = 0.8 if explanation else 0.5

            return selected_paragraph, explanation, relevance_score

        except Exception as e:
            return paragraphs[0], f"Ошибка анализа релевантности: {e}", 0.3
    
    def generate_snippet(self, paragraph: str, query: str) -> str:
        """Генерация суммаризованного сниппета из абзаца"""
        prompt = f"""
Ты эксперт по созданию сниппетов для поисковых систем. Создай краткий, информативный сниппет из данного абзаца, который будет релевантен к запросу пользователя.

Запрос пользователя: "{query}"

Исходный абзац: "{paragraph}"

Требования к сниппету:
1. Длина: 150-300 символов
2. Должен содержать ключевую информацию, релевантную запросу
3. Должен быть понятным и информативным
4. Сохрани важные детали, но сделай текст более сжатым
5. Начни с самой важной информации
6. Используй многоточие (...) если текст обрезан

Верни только готовый сниппет без дополнительных комментариев.
"""
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Ты эксперт по созданию сниппетов для поисковых систем. Создавай краткие, информативные сниппеты."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            # В случае ошибки создаем простой сниппет
            snippet = paragraph[:250]
            if len(paragraph) > 250:
                snippet += "..."
            return snippet
    
    def assess_factual_accuracy(self, snippet: str, original_paragraph: str) -> Tuple[float, str]:
        """Оценка фактологической точности сниппета"""
        prompt = f"""
Ты эксперт по проверке фактологической точности текстов. Твоя задача - проверить, содержится ли информация из сниппета в исходном абзаце.

Исходный абзац из документа:
"{original_paragraph}"

Сгенерированный сниппет:
"{snippet}"

Инструкции:
1. Проверь, что вся ключевая информация из сниппета присутствует в исходном абзаце
2. Учти, что сниппет может быть сокращенной версией, но не должен содержать выдуманной информации
3. Оцени фактологическую точность по шкале от 0.0 до 1.0:
   - 1.0: Вся информация из сниппета точно соответствует исходному тексту
   - 0.8-0.9: Большая часть информации соответствует, есть незначительные изменения формулировок
   - 0.6-0.7: Основная информация соответствует, но есть некоторые неточности
   - 0.4-0.5: Часть информации соответствует, но есть существенные расхождения
   - 0.0-0.3: Информация в сниппете не соответствует исходному тексту

ТРЕБОВАНИЕ К ФОРМАТУ ОТВЕТА:
Верни ответ ТОЛЬКО в формате JSON с двумя полями:
{{
    "result": [число от 0.0 до 1.0],
    "reasoning": "[краткое объяснение оценки]"
}}

Важно: Ответ должен быть валидным JSON без дополнительного текста.
"""
        
        try:
            response = self.openai_client.responses.parse(
                model=self.quality_assessment_model,
                input=[
                    {
                        "role": "system",
                        "content": "Ты эксперт по проверке фактологической точности. Будь строгим в оценке, но учитывай, что сниппет может быть сокращенной версией."
                    },
                    {"role": "user", "content": prompt}
                ],
                text_format=QualityScore,
            )

            structured: QualityScore = response.output_parsed
            score = max(0.0, min(1.0, float(structured.result)))
            explanation = structured.reasoning or "Объяснение не предоставлено"

            return score, explanation

        except Exception as e:
            try:
                return self._parse_old_format(str(e))
            except Exception:
                return 0.3, f"Ошибка оценки фактологической точности: {e}"
    
    def assess_intent_relevance(self, snippet: str, query: str) -> Tuple[float, str]:
        """Оценка релевантности сниппета к пользовательскому интенту"""
        prompt = f"""
Ты эксперт по анализу релевантности контента. Твоя задача - оценить, насколько хорошо сниппет отвечает на пользовательский запрос.

Пользовательский запрос: "{query}"

Сниппет: "{snippet}"

Инструкции:
1. Оцени, понятно ли по сниппету, что документ содержит решение пользовательской задачи
2. Сниппет не обязан полностью решать задачу, но должен давать четкое понимание релевантности
3. Оцени релевантность по шкале от 0.0 до 1.0:
   - 1.0: Сниппет четко показывает, что документ решает задачу пользователя
   - 0.8-0.9: Сниппет хорошо показывает релевантность, есть понимание решения
   - 0.6-0.7: Сниппет частично показывает релевантность, но не очень ясно
   - 0.4-0.5: Сниппет слабо связан с запросом, релевантность неочевидна
   - 0.0-0.3: Сниппет не релевантен запросу пользователя

ТРЕБОВАНИЕ К ФОРМАТУ ОТВЕТА:
Верни ответ ТОЛЬКО в формате JSON с двумя полями:
{{
    "result": [число от 0.0 до 1.0],
    "reasoning": "[краткое объяснение оценки]"
}}

Важно: Ответ должен быть валидным JSON без дополнительного текста.
"""
        
        try:
            response = self.openai_client.responses.parse(
                model=self.quality_assessment_model,
                input=[
                    {
                        "role": "system",
                        "content": "Ты эксперт по анализу релевантности контента. Оценивай, насколько хорошо сниппет отвечает на пользовательский запрос."
                    },
                    {"role": "user", "content": prompt}
                ],
                text_format=QualityScore,
            )

            structured: QualityScore = response.output_parsed
            score = max(0.0, min(1.0, float(structured.result)))
            explanation = structured.reasoning or "Объяснение не предоставлено"

            return score, explanation

        except Exception as e:
            try:
                return self._parse_old_format(str(e))
            except Exception:
                return 0.3, f"Ошибка оценки релевантности интента: {e}"
    
    def assess_snippet_quality(self, snippet: str, original_paragraph: str, query: str) -> QualityAssessment:
        """Полная оценка качества сниппета"""
        print("Оцениваем фактологическую точность...")
        factual_score, factual_reasoning = self.assess_factual_accuracy(snippet, original_paragraph)
        
        print("Оцениваем релевантность интента...")
        intent_score, intent_reasoning = self.assess_intent_relevance(snippet, query)
        
        # Общая оценка качества - средневзвешенное значение
        overall_quality = (factual_score * 0.6 + intent_score * 0.4)
        
        return QualityAssessment(
            factual_accuracy=factual_score,
            factual_reasoning=factual_reasoning,
            intent_relevance=intent_score,
            intent_reasoning=intent_reasoning,
            overall_quality=overall_quality
        )
    
    def generate_snippet_for_query(self, query: str, url: str) -> SnippetResult:
        """Основная функция генерации сниппета"""
        try:
            # 1. Загружаем документ
            print(f"Загружаем документ: {url}")
            html_content = self.download_document(url)
            
            # 2. Парсим HTML
            print("Парсим HTML...")
            paragraphs = self.parse_html(html_content)
            print(f"Найдено {len(paragraphs)} абзацев")
            
            # 3. Извлекаем ключевые слова
            keywords = self.extract_keywords(query)
            print(f"Ключевые слова: {keywords}")
            
            # 4. Находим релевантные абзацы
            relevant_paragraphs = self.find_relevant_paragraphs(paragraphs, keywords)
            print(f"Найдено {len(relevant_paragraphs)} релевантных абзацев")
            
            if not relevant_paragraphs:
                return SnippetResult(
                    reasoning="Не найдено абзацев, содержащих ключевые слова из запроса",
                    snippet="Документ не содержит релевантной информации по вашему запросу",
                    relevance_score=0.0
                )
            
            # 5. Находим самый релевантный абзац
            print("Анализируем релевантность через OpenAI...")
            best_paragraph, reasoning, relevance_score = self.get_most_relevant_paragraph(relevant_paragraphs, query)
            
            # 6. Генерируем сниппет
            print("Генерируем сниппет...")
            snippet = self.generate_snippet(best_paragraph, query)
            
            # 7. Оцениваем качество сниппета
            print("Оцениваем качество сниппета...")
            quality_assessment = self.assess_snippet_quality(snippet, best_paragraph, query)
            
            return SnippetResult(
                reasoning=reasoning,
                snippet=snippet,
                relevance_score=relevance_score,
                quality_assessment=quality_assessment
            )
            
        except Exception as e:
            return SnippetResult(
                reasoning=f"Ошибка обработки: {e}",
                snippet="Не удалось сгенерировать сниппет",
                relevance_score=0.0
            )


def main():
    """Главная функция CLI"""
    parser = argparse.ArgumentParser(
        description="Генератор сниппетов из веб-документов",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python snippet_generator.py "как настроить Python" https://python.org/doc/
  python snippet_generator.py "установка Docker" https://docs.docker.com/get-started/
        """
    )
    
    parser.add_argument("query", help="Поисковый запрос")
    parser.add_argument("url", help="URL документа для анализа")
    parser.add_argument("--api-key", help="OpenAI API ключ (или установи OPENAI_API_KEY)")
    
    args = parser.parse_args()
    
    # Получаем API ключ
    api_key = args.api_key or os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Ошибка: Не указан OpenAI API ключ. Используйте --api-key или установите OPENAI_API_KEY")
        sys.exit(1)
    
    # Создаем генератор и запускаем
    generator = SnippetGenerator(api_key)
    result = generator.generate_snippet_for_query(args.query, args.url)
    
    # Выводим результат
    print("\n" + "="*60)
    print("РЕЗУЛЬТАТ ГЕНЕРАЦИИ СНИППЕТА")
    print("="*60)
    print(f"\nЗапрос: {args.query}")
    print(f"URL: {args.url}")
    print(f"\nРизонинг: {result.reasoning}")
    print(f"Релевантность: {result.relevance_score:.2f}")
    
    # Выводим оценки качества, если они есть
    if result.quality_assessment:
        print(f"\nОЦЕНКА КАЧЕСТВА:")
        print(f"Фактологическая точность: {result.quality_assessment.factual_accuracy:.2f}")
        print(f"  Объяснение: {result.quality_assessment.factual_reasoning}")
        print(f"Релевантность интента: {result.quality_assessment.intent_relevance:.2f}")
        print(f"  Объяснение: {result.quality_assessment.intent_reasoning}")
        print(f"Общая оценка качества: {result.quality_assessment.overall_quality:.2f}")
    
    print(f"\nСНИППЕТ:")
    print("-" * 40)
    print(result.snippet)
    print("-" * 40)


if __name__ == "__main__":
    main()
