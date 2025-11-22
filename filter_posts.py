import json
import os

def main():
    # 1. Проверяем наличие входных файлов
    if not os.path.exists("reddit_posts.json"):
        print("Ошибка: Файл reddit_posts.json не найден. Запустите сначала get_posts.py")
        return

    if not os.path.exists("redacted.json"):
        print("Ошибка: Файл redacted.json не найден. Создайте его с помощью LLM на основе reddit_posts.json")
        return

    # 2. Загружаем посты и результаты классификации
    with open("reddit_posts.json", "r", encoding="utf-8") as f:
        posts = json.load(f)

    with open("redacted.json", "r", encoding="utf-8") as f:
        classified = json.load(f)

    # 3. Создаем словарь классификации для быстрого поиска по ID
    class_by_id = {c["id"]: c for c in classified}

    needed_posts = []

    for p in posts:
        cls = class_by_id.get(p["id"])
        
        # Если пост не был классифицирован или помечен как "не нужен" (keep=False)
        if not cls or not cls.get("keep"):
            continue

        # 4. Собираем объект "нужного" поста
        needed_posts.append({
            "id": p["id"],
            "subreddit": p["subreddit"],
            "title": p["title"],
            "selftext": p.get("selftext", ""),
            "tag": cls.get("tag"),
            "reason": cls.get("reason"),
            "permalink": p["permalink"],
            # Формируем URL для API запроса комментариев
            "comments_url": f"https://old.reddit.com/r/{p['subreddit']}/comments/{p['id']}.json",
        })

    print(f"Всего постов: {len(posts)}")
    print(f"Отобрано полезных: {len(needed_posts)}")

    # 5. Сохраняем результат
    with open("needed_posts.json", "w", encoding="utf-8") as f:
        json.dump(needed_posts, f, ensure_ascii=False, indent=2)
    
    print("Результат сохранен в needed_posts.json")

if __name__ == "__main__":
    main()