import requests
import json

URL = "https://old.reddit.com/user/katrechko48/m/trpg/top/.json?t=week"
HEADERS = {"User-Agent": "Mozilla/5.0"}

resp = requests.get(URL, headers=HEADERS)
resp.raise_for_status()
data = resp.json()
children = data["data"]["children"]
print("Всего постов:", len(children))

posts = []
for child in children:
    d = child["data"]
    post = {
        "id": d["id"],                        # короткий id, типа "1p2ramr"
        "fullname": d["name"],                # полный id, типа "t3_1p2ramr"
        "title": d["title"],                  # заголовок поста
        "is_self": d["is_self"],              # self-пост или нет
        "subreddit": d["subreddit"],          # сабреддит
        "score": d["score"],                  # рейтинг
        "num_comments": d["num_comments"],    # число комментов
        "selftext": d.get("selftext", ""),    # текст поста (может быть "")
        "permalink": "https://old.reddit.com" + d["permalink"],  # ссылка
    }

    posts.append(post)

for post in posts[:3]:  # выводим первые три поста
    print(post['title'], '| is_self =', post['is_self'], '| score =', post['score'])

self_posts = [post for post in posts if post['is_self']]
print("Число self-постов:", len(self_posts))
for post in self_posts[:5]:  # выводим первые пять self-постов
    print(post['title'], '| score =', post['score'])

with open("reddit_posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=2)
