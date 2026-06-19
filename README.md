# Пайплайн анализа описаний фильмов Netflix через LLM

Тема: автоматический анализ контента Netflix. Скрипт читает описания фильмов и сериалов из CSV, отправляет их в LLM через API и сохраняет структурированный результат в JSON.

## Состав
- Входные данные: CSV-файл с фильмами и сериалами Netflix
- Скрипт на Python (отправка запросов в LLM через API)
- OpenRouter API (бесплатный доступ к LLM)
- Выходные данные: JSON-файл с результатами анализа

## Что анализирует LLM
Для каждого фильма или сериала модель определяет:
- `mood` — настроение (`light` / `dark` / `neutral`)
- `target_audience` — целевая аудитория (`kids` / `family` / `teens` / `adults`)
- `key_themes` — 2–3 ключевые темы сюжета

## Структура проекта
```
netflix-llm-pipeline/
├── pipeline.py                  # основной скрипт
├── requirements.txt             # зависимости
├── .env.example                 # пример файла с ключом
├── .gitignore
├── data/
│   └── netflix_film_clean.csv   # входные данные (46 записей)
└── output/
    └── results.json             # результат работы скрипта (20 записей)
```

## Зависимости
- `openai` — библиотека для запросов к API
- `python-dotenv` — загрузка ключа из `.env`

## Запуск

1) Установить зависимости:

   `pip install -r requirements.txt`

2) Получить бесплатный API-ключ на [openrouter.ai](https://openrouter.ai/) (регистрация без карты → Keys → Create Key).

3) Скопировать `.env.example` в `.env` и вписать ключ:

   `cp .env.example .env`

   Открыть `.env` и заменить `your_key_here` на реальный ключ:
   ```
   OPENROUTER_API_KEY=ваш_ключ_сюда
   ```

4) Запустить скрипт:

   `python pipeline.py`

Результат появится в `output/results.json`.

## Настройка

В начале файла `pipeline.py` можно изменить:
- `INPUT_FILE` — путь к входному CSV
- `LIMIT` — количество обрабатываемых строк (по умолчанию 20)
- `MODEL` — модель OpenRouter (по умолчанию `openrouter/free` — автовыбор доступной бесплатной модели)

## Пример входных данных
Файл `data/netflix_film_clean.csv`, колонки `title` и `description`:

| title | description |
|---|---|
| 3 Heroines | Three Indonesian women break records by becoming the first of their nation to medal in archery... |
| Blue Planet II | This sequel to the award-winning nature series "Blue Planet" dives beneath Earth's oceans... |
| Bobby | Raj, the son of strict, wealthy parents, falls in love with Bobby, the daughter of a poor fisherman... |

## Пример выходных данных
Одна запись из `output/results.json`:
```json
{
  "title": "3 Heroines",
  "description": "Three Indonesian women break records by becoming the first of their nation to medal in archery at the Seoul Olympics in the summer of 1988.",
  "analysis": {
    "mood": "light",
    "target_audience": "family",
    "key_themes": [
      "sport",
      "achievement",
      "national pride"
    ]
  }
}
```

## Ограничения
- Бесплатные модели OpenRouter имеют лимит 20 запросов в минуту и 200 в день
- Скрипт делает паузу 2 секунды между запросами, чтобы не превышать лимит
- Язык `key_themes` может варьироваться — модель сама выбирает язык ответа
