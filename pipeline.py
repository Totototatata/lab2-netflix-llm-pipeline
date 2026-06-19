import csv
import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI


INPUT_FILE = "data/netflix_film_data.csv"
OUTPUT_FILE = "output/results.json"
LIMIT = 20

MODEL = "openrouter/free"

PROMPT_TEMPLATE = """Ты помогаешь анализировать описания фильмов и сериалов Netflix.

Описание: "{description}"

Определи:
1. mood - общее настроение (одно из: light, dark, neutral)
2. target_audience - целевая аудитория (одно из: kids, family, teens, adults)
3. key_themes - список из 2-3 ключевых тем сюжета (короткие слова или фразы)

Ответь СТРОГО в формате JSON и больше ничего не пиши. Пример формата:
{{"mood": "dark", "target_audience": "adults", "key_themes": ["месть", "криминал"]}}
"""


def get_client():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise SystemExit(
            "Не найден OPENROUTER_API_KEY. "
            "Скопируй .env.example в .env и впиши туда свой ключ."
        )
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)


def clean_json_text(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[len("json"):]
    return text.strip()


def analyze_description(client, description):
    prompt = PROMPT_TEMPLATE.format(description=description)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    raw_text = response.choices[0].message.content
    cleaned = clean_json_text(raw_text)
    return json.loads(cleaned)


def main():
    client = get_client()
    results = []

    with open(INPUT_FILE, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)[:LIMIT]

    for i, row in enumerate(rows, start=1):
        title = row["title"]
        description = row["description"]
        print(f"[{i}/{len(rows)}] Обрабатываю: {title}")

        try:
            analysis = analyze_description(client, description)
        except Exception as e:
            print(f"  Ошибка при обработке '{title}': {e}")
            analysis = {"error": str(e)}

        results.append({
            "title": title,
            "description": description,
            "analysis": analysis,
        })

        time.sleep(2)

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nГотово! Результаты сохранены в {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
