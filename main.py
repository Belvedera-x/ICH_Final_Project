import mysql_connector as db
import formatter
import log_writer
import log_stats
import config


def prompt_choice():
    print("\n=== Поиск фильмов по базе ===")
    print("*"*50)
    print("1 — Поиск по ключевому слову (в названии)")
    print("2 — Поиск по жанру или диапазону года выпуска или просто году выпуска")
    print("3 — Показать 5 популярных запросов")
    print("4 — Показать 5 последних запросов")
    print("0 — Выход")
    print("*" * 50)
    return input("Выберите пункт: ").strip()

def print_line_decorator(func):
    def wrapper(*args, **kwargs):
        print("_" * 125)
        result = func(*args, **kwargs)
        print("_" * 125)
        return result
    return wrapper

def search_keyword_flow():
    while True:
        kw = input("Введите ключевое слово или Enter для возврата): ").strip()
        print("*"*125)
        if not kw:
            return
        offset = 0
        while True:
            movies = db.search_by_keyword(kw, offset=offset, limit=config.PAGE_SIZE)
            formatter.print_movies(movies)
            log_writer.log_search("keyword", {"keyword": kw, "offset": offset}, len(movies))
            if len(movies) < config.PAGE_SIZE:
                print("Это все результаты соответствующие вашему выбору.")
                break
            more = input("Показать ещё 10? (y/N): ").strip().lower()
            print("*" * 125)
            if more != "y":
                break
            offset += config.PAGE_SIZE

def search_genre_flow():
    genres = db.list_genres()
    miny, maxy = db.get_year_range()
    print("Доступные жанры:")
    for g in genres:
        print(f" - {g}")
    print(f"Годы в базе: от {miny} до {maxy}")

    genre = input("Выберите жанр (скопируйте в списке либо оставьте пустым, если не нужно): ").strip()
    if genre and genre not in genres:
        print("Неверный жанр, поиск без жанра.")
        genre = None
    elif not genre:
        genre = None

    year_from = year_to = None
    years = input("Укажите диапазон года выпуска (например: 1990-2006, 2008 или Enter для вывода всех): ").strip()
    if years:
        try:
            if "-" in years:
                parts = years.split("-")
                year_from = int(parts[0])
                year_to = int(parts[1])
            else:
                year_from = year_to = int(years)
        except ValueError:
            print("Неверный формат года, поиск по всем годам.")
            year_from = year_to = None

        # корректировка в пределах miny/maxy
        if year_from is not None and miny is not None:
            year_from = max(year_from, miny)
        if year_to is not None and maxy is not None:
            year_to = min(year_to, maxy)
    print("*" * 125)
    # --- постраничный вывод ---
    offset = 0
    while True:
        movies = db.search_films(
            genre=genre,
            year_from=year_from,
            year_to=year_to,
            offset=offset,
            limit=config.PAGE_SIZE
        )
        formatter.print_movies(movies)
        log_writer.log_search(
            "genre",
            {
                "genre": genre,
                "year_from": year_from,
                "year_to": year_to,
                "offset": offset
            },
            len(movies)
        )
        if len(movies) < config.PAGE_SIZE:
            print("Это все результаты соответствующие вашему выбору.")
            break
        more = input("Показать ещё 10? (y/N): ").strip().lower()
        if more != "y":
            break
        offset += config.PAGE_SIZE


def show_stats():
    """Выводит топ 5 запросов из MongoDB."""
    print("\nТоп 5 запросов (по частоте):")
    print("_"*80)
    for rec in log_stats.top_n_queries():
        key = rec["_id"]
        count = rec["count"]

        if key.get("type") == "keyword":
            # поиск по ключевому слову
            print(f"Ключевое слово «{key.get('keyword', '')}» — {count} раз(а)")
        else:
            # поиск по жанру
            genre = key.get("genre", "—")
            y1 = key.get("year_from")
            y2 = key.get("year_to")

            if y1 and y2:
                years = f"{y1}-{y2}" if y1 != y2 else str(y1)
            else:
                years = "все годы"

            print(f"Жанр «{genre}», годы: {years} — {count} раз(а)")
    print("-"*80)

@print_line_decorator
def print_last_searches():
    """Выводит 5 последних запросов из MongoDB."""
    print(f"\nПоследние 5 запросов:")

    for r in log_stats.last_n_searches():
        ts = r.get("timestamp")
        search_type = r.get("type")
        params = r.get("params", {})

        offset = params.get("offset", 0)
        limit = params.get("limit", 10)
        start = offset + 1
        end = offset + limit

        result = ""

        if search_type == "genre":
            genre = params.get("genre")
            year_from = params.get("year_from")
            year_to = params.get("year_to")

            if genre and year_from and year_to:
                result = f"поиск по жанру {genre}, фильмы {start}–{end}, годы {year_from}–{year_to}"
            elif genre and (year_from or year_to):
                yf = year_from if year_from else ""
                yt = year_to if year_to else ""
                result = f"поиск по жанру {genre}, фильмы {start}–{end}, годы {yf}–{yt}"
            elif genre:
                result = f"поиск по жанру {genre}, фильмы {start}–{end}"
            elif year_from or year_to:
                yf = year_from if year_from else ""
                yt = year_to if year_to else ""
                result = f"поиск по годам {yf}–{yt}, фильмы {start}–{end}"
            else:
                result = f"вывод первых {limit} фильмов, фильмы {start}–{end}"

        elif search_type == "keyword":
            keyword = params.get("keyword")
            result = f"поиск по ключевому слову \"{keyword}\", фильмы {start}–{end}"

        print(f"{ts} — {result}")

def main():
    print("Sakila Movie Search — интерактивное приложение")
    try:
        while True:
            choice = prompt_choice()
            if choice == "1":
                search_keyword_flow()
            elif choice == "2":
                search_genre_flow()
            elif choice == "3":
                show_stats()
            elif choice == "4":
                print_last_searches()
            elif choice == "0":
                print("Поиск закончен.Всего хорошего!")
                return
            else:
                print("Неверный выбор — попробуйте снова.")
    except KeyboardInterrupt:
        print("\nПрерывание, поиск закончен.")
    except Exception as exc:
        print(f"Произошла непредвиденная ошибка: {exc}")

if __name__ == "__main__":
    main()


