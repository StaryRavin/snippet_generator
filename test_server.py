#!/usr/bin/env python3
"""
Простой HTTP сервер для тестирования программы
"""

import http.server
import socketserver
import os
import threading
import time

def start_server():
    """Запуск тестового сервера"""
    PORT = 8000
    
    class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"Сервер запущен на http://localhost:{PORT}")
        print("Доступные файлы:")
        print("- http://localhost:8000/test_russian_doc.html")
        print("Нажмите Ctrl+C для остановки")
        httpd.serve_forever()

if __name__ == "__main__":
    start_server()
