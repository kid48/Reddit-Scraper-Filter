# https://www.reddit.com/r/rpg/comments/1p1zrhl.json

import requests
import json
import time

def get_reddit_comments(url):
    HEADERS = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(url, headers=HEADERS)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Ошибка при получении {url}: {e}")
        return None

def extract_comment_tree(comments_listing: dict):
    """
    Принимает второй элемент JSON-ответа Reddit (comments),
    возвращает список комментариев с вложенными replies.
    """
    def process_children(children):
        result = []
        for ch in children:
            # t1 = comment, t3 = пост, more = догрузка и т.п.
            if ch.get("kind") != "t1":
                continue

            d = ch["data"]
            node = {
                "id": d.get("id"),
                "author": d.get("author"),
                "score": d.get("score"),
                "body": d.get("body"),
                "created_utc": d.get("created_utc"),
                "replies": []
            }

            replies = d.get("replies")
            # replies либо "", либо ещё один Listing с children
            if isinstance(replies, dict):
                node["replies"] = process_children(replies["data"]["children"])

            result.append(node)
        return result

    return process_children(comments_listing["data"]["children"])

if __name__ == "__main__":
    # 1. Загружаем отфильтрованные посты
    try:
        with open("needed_posts.json", "r", encoding="utf-8") as f:
            needed_posts = json.load(f)
    except FileNotFoundError:
        print("Файл needed_posts.json не найден. Сначала запустите need_post.py")
        exit()

    final_dataset = []

    print(f"Найдено постов для обработки: {len(needed_posts)}")

    for i, post in enumerate(needed_posts, 1):
        print(f"[{i}/{len(needed_posts)}] Скачиваем комментарии для: {post['title']}...")
        
        data = get_reddit_comments(post["comments_url"])
        
        if data and len(data) >= 2:
            # data[0] — это листинг самого поста (t3)
            # data[1] — это листинг комментариев (t1)
            comments_listing = data[1]
            comment_tree = extract_comment_tree(comments_listing)
            
            # Добавляем комментарии прямо в объект поста
            post["comments"] = comment_tree
            final_dataset.append(post)
        else:
            print(f"  Не удалось получить данные для {post['id']}")

        # Пауза, чтобы не получить бан по IP (Rate Limit)
        time.sleep(2)

    # 2. Сохраняем итоговый результат
    with open("final_dataset.json", "w", encoding="utf-8") as f:
        json.dump(final_dataset, f, ensure_ascii=False, indent=2)

    print(f"\nГотово! Обработано постов: {len(final_dataset)}")
    print("Результат сохранен в final_dataset.json")
