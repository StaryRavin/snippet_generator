#!/bin/bash
# Скрипт для запуска генератора сниппетов

echo "=== Генератор сниппетов ==="
echo ""

# Проверяем наличие виртуального окружения
if [ ! -d "venv" ]; then
    echo "Создаем виртуальное окружение..."
    python3 -m venv venv
fi

# Активируем виртуальное окружение
echo "Активируем виртуальное окружение..."
source venv/bin/activate

# Устанавливаем зависимости
echo "Устанавливаем зависимости..."
pip install -r requirements.txt

echo ""
echo "Готово! Теперь вы можете использовать программу:"
echo ""
echo "1. Установите OpenAI API ключ:"
echo "   export OPENAI_API_KEY='your-api-key-here'"
echo ""
echo "2. Запустите программу:"
echo "   python snippet_generator.py 'ваш запрос' 'https://example.com'"
echo ""
echo "3. Или запустите демо-тест:"
echo "   python test_demo.py"
echo ""
echo "Примеры использования:"
echo "   python snippet_generator.py 'как установить Python' 'https://python.org/downloads/'"
echo "   python snippet_generator.py 'что такое Docker' 'https://docs.docker.com/get-started/'"
