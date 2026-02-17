"""
Вспомогательные функции для краулера
"""

import os
import re
import logging
from urllib.parse import urlparse
from typing import Optional


def clean_filename(filename: str) -> str:
    """
    Очищает имя файла от недопустимых символов

    Args:
        filename: исходное имя файла

    Returns:
        str: очищенное имя файла
    """
    # Заменяем недопустимые символы на подчеркивание
    invalid_chars = r'[<>:"/\\|?*]'
    cleaned = re.sub(invalid_chars, '_', filename)

    # Ограничиваем длину имени файла
    if len(cleaned) > 200:
        name, ext = os.path.splitext(cleaned)
        cleaned = name[:195] + ext

    return cleaned


def validate_url(url: str) -> bool:
    """
    Проверяет валидность URL

    Args:
        url: URL для проверки

    Returns:
        bool: True если URL валидный
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Настройка логирования

    Args:
        level: уровень логирования

    Returns:
        logging.Logger: настроенный логгер
    """
    # Создаем директорию для логов
    os.makedirs("logs", exist_ok=True)

    # Настраиваем логирование
    logging.basicConfig(
        level=getattr(logging, level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/crawler.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    return logging.getLogger(__name__)


def get_page_size(filepath: str) -> Optional[int]:
    """
    Получает размер файла страницы

    Args:
        filepath: путь к файлу

    Returns:
        Optional[int]: размер файла в байтах или None
    """
    try:
        return os.path.getsize(filepath)
    except OSError:
        return None