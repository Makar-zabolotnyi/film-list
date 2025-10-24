import sys
import csv

filename = "netflix_list.csv"

# === 1. Зчитування CSV ===
try:
    with open(filename, "r", encoding="utf-8-sig", errors="ignore") as f:
        reader = csv.reader(f)
        data = list(reader)
except IOError:
    print("Помилка: файл не знайдено або недоступний.")
    sys.exit(1)

if not data:
    print("Файл порожній.")
    sys.exit(1)

header = data[0]
rows = data[1:]

# Функція для безпечного доступу
def get(r, name, default=""):
    try:
        idx = header.index(name)
        return r[idx]
    except (ValueError, IndexError):
        return default

def safe_float(v):
    try:
        return float(v)
    except ValueError:
        return None

# === 2. Приклади записів із рейтингом > 7.5 ===
high_rated = [r for r in rows if safe_float(get(r, "rating")) and safe_float(get(r, "rating")) > 7.5]

print("=== Приклади записів із рейтингом > 7.5 ===")
for r in high_rated[:5]:
    print([get(r, "title"), get(r, "rating"), get(r, "startYear")])

# === 3. Англомовні шоу після 2015 ===
def english_recent_shows(data):
    for r in data:
        try:
            language = get(r, "language").lower()
            end_year = int(get(r, "endYear", "0"))
            show_type = get(r, "type").lower()
            if language == "english" and end_year > 2015 and show_type in ("movie", "tvseries"):
                yield [get(r, "title"), get(r, "type"), get(r, "endYear")]
        except ValueError:
            continue

print("\n=== Англомовні шоу/фільми після 2015 ===")
for i, row in enumerate(english_recent_shows(rows)):
    if i == 5:
        break
    print(row)
    
# === 4. Ітератор акторського складу ===
class CastIterator:
    def __init__(self, data):
        self.data = data
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.index < len(self.data):
            r = self.data[self.index]
            self.index += 1
            cast = get(r, "cast")
            if len(cast) > 50:
                return cast
        raise StopIteration

print("\n=== Перші 10 довгих акторських складів ===")
print(enumerate(CastIterator(rows)))
for i, c in enumerate(CastIterator(rows)):
    if i == 10:
        break
    print(c)

# === 5. Статистика ===
def is_truthy(v):
    if v is None:
        return False
    s = str(v).strip().lower()
    return s in ("1", "true", "yes", "y", "t")

def dataset_stats(data):
    # Рахуємо як дорослі ті записи, де поле isAdult містить одне з "truthy" значень
    adult_count = sum(1 for r in data if is_truthy(get(r, "isAdult")))

    # Формуємо список рейтингів тільки для записів з достатньою кількістю голосів (>1000).
    # Тут робимо безпечну перевірку numVotes — спочатку приводимо до рядка, видаляємо пробіли
    # і перевіряємо чи можна перетворити в int. Якщо так і значення >1000, беремо рейтинг.
    rated = []
    for r in data:
        nv = get(r, "numVotes", "").strip()
        try:
            if nv == "":
                continue
            # деякі CSV можуть мати десяткові або нечислові значення, тому через float->int
            nv_int = int(float(nv))
        except (ValueError, TypeError):
            continue
        if nv_int > 1000:
            val = safe_float(get(r, "rating"))
            if val is not None:
                rated.append(val)
    rated = [r for r in rated if r is not None]
    avg_rating = sum(rated) / len(rated) if rated else 0.0
    return adult_count, avg_rating

adult_count, avg_rating = dataset_stats(rows)
print("\n=== Статистика ===")
print("Кількість шоу/фільмів для дорослих:", adult_count)
print("Середній рейтинг (numVotes > 1000):", round(avg_rating, 2))

# === 6. Шоу з >10 епізодів і рейтингом > середнього ===
titles = []
for r in rows:
    episodes = get(r, "episodes")
    rating = safe_float(get(r, "rating"))
    if (
        episodes.isdigit()
        and int(episodes) > 10
        and rating is not None
        and rating > avg_rating
    ):
        titles.append(get(r, "title"))

print("\n=== Шоу з >10 епізодів і рейтингом вище середнього ===")
if titles:
    for t in titles[:10]:
        print(t)
else:
    print("Немає записів, що відповідають критеріям.")
