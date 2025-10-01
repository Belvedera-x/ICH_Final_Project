
def print_movies(movies: []):
    """Показывает список фильмов в табличном виде. Одна строка — фильм."""
    if not movies:
        print("Ничего не найдено.")
        return
    counter = 1
    for m in movies:
        title = m.get("title")
        year = m.get("release_year")
        cats = m.get("categories") or "-"
        rating = m.get("rating") or "-"
        desc = (m.get("description") or "").strip()
        print(f"{counter}. {title} ({year}) — {cats} ({rating})")
        counter += 1
        if desc:
            # краткое описание
            short = desc if len(desc) <= 120 else desc[:117] + "..."
            print(f"    {short}")

    print("*"*125)
