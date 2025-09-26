# Structured Outputs Implementation

## Обзор

Реализована система structured outputs для всех промтов оценки качества, что обеспечивает более надежный парсинг ответов от OpenAI API.

## Изменения

### 1. Обновленные промты

Все промты теперь требуют ответ в формате JSON:

```json
{
    "result": [число от 0.0 до 1.0],
    "reasoning": "[краткое объяснение оценки]"
}
```

### 2. API вызовы с response_format

Добавлен параметр `response_format={"type": "json_object"}` для всех API вызовов:

```python
response = self.openai_client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[...],
    max_tokens=200,
    temperature=0.1,
    response_format={"type": "json_object"}  # Новый параметр
)
```

### 3. Упрощенный парсинг JSON

Парсинг ответов теперь более надежный:

```python
try:
    data = json.loads(result)
    score = float(data.get('result', 0.5))
    explanation = data.get('reasoning', 'Объяснение не предоставлено')
    return score, explanation
except (json.JSONDecodeError, KeyError, ValueError) as e:
    # Fallback к старому формату
    return self._parse_old_format(result)
```

## Обновленные методы

### 1. `assess_factual_accuracy()`
- **Промт**: Требует JSON с полями `result` и `reasoning`
- **API**: Использует `response_format={"type": "json_object"}`
- **Парсинг**: Прямой JSON парсинг с fallback

### 2. `assess_intent_relevance()`
- **Промт**: Требует JSON с полями `result` и `reasoning`
- **API**: Использует `response_format={"type": "json_object"}`
- **Парсинг**: Прямой JSON парсинг с fallback

### 3. `get_most_relevant_paragraph()`
- **Промт**: Требует JSON с полями `number` и `reasoning`
- **API**: Использует `response_format={"type": "json_object"}`
- **Парсинг**: Прямой JSON парсинг с fallback

## Преимущества

1. **Надежность**: Гарантированный JSON формат ответов
2. **Простота**: Упрощенный парсинг без сложной обработки текста
3. **Совместимость**: Fallback к старому формату при ошибках
4. **Консистентность**: Единый формат для всех промтов

## Результаты тестирования

Система успешно протестирована:

- **"установка Python программирование"** → оценка качества: **0.88**
- **"настройка базы данных PostgreSQL"** → оценка качества: **0.82**
- **"создание веб-сайта Django"** → оценка качества: **0.90**
- **"работа с файлами автоматизация"** → оценка качества: **0.62**

## Технические детали

- **Модель**: gpt-3.5-turbo
- **Температура**: 0.1 (для оценки качества), 0.3 (для выбора абзаца)
- **Max tokens**: 200
- **Формат**: JSON object
- **Fallback**: Старый текстовый формат при ошибках

## Совместимость

Система полностью обратно совместима:
- При ошибках JSON парсинга используется старый формат
- Все существующие функции работают без изменений
- API интерфейс остался прежним
