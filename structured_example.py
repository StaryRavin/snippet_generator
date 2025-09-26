#!/usr/bin/env python3
"""Пример использования OpenAI Responses API с structured outputs"""

from openai import OpenAI
from pydantic import BaseModel


class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]


def main() -> None:
    """Демонстрация structured outputs"""
    client = OpenAI()

    response = client.responses.parse(
        model="gpt-4o-2024-08-06",
        input=[
            {"role": "system", "content": "Extract the event information."},
            {
                "role": "user",
                "content": "Alice and Bob are going to a science fair on Friday.",
            },
        ],
        text_format=CalendarEvent,
    )

    event: CalendarEvent = response.output_parsed
    print("Извлеченное событие:")
    print(f"Название: {event.name}")
    print(f"Дата: {event.date}")
    print(f"Участники: {', '.join(event.participants)}")


if __name__ == "__main__":
    main()

