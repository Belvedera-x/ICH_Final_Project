import pymysql
from config import dbconfig


def get_connection():
    return pymysql.connect(**dbconfig)

def search_by_keyword(keyword: str, offset: int = 0, limit: int = 10):
    sql = ("""
            SELECT f.film_id, f.title, description, f.release_year, c.name AS categories, 
                    CASE rating
                           WHEN 'G' THEN '0+'
                           WHEN 'PG' THEN '6+'
                           WHEN 'PG-13' THEN '13+'
                           WHEN 'R' THEN '16+'
                           WHEN 'NC-17' THEN '18+'
                           ELSE rating
                    END AS rating
            FROM film f
            LEFT JOIN film_category fc ON f.film_id = fc.film_id
            LEFT JOIN category c ON fc.category_id = c.category_id
            WHERE LOWER(f.title) LIKE %s
            GROUP BY f.film_id, f.title, f.release_year
            ORDER BY f.title ASC
            LIMIT %s OFFSET %s"""
        )
    like = f"%{keyword.lower()}%"
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (like, limit, offset))
                return cur.fetchall()
    except Exception as e:
        print("Ошибка поиска по ключевому слову:", e)
        return []



def list_genres():
    sql = "SELECT name FROM category ORDER BY name"
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return [r["name"] for r in cur.fetchall()]
    except Exception as e:
        print("Ошибка получения жанров:", e)
        return []


def get_year_range():
    sql = "SELECT MIN(release_year) AS miny, MAX(release_year) AS maxy FROM film"
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                r = cur.fetchone()
                return r.get("miny"), r.get("maxy")
    except Exception as e:
        print("Ошибка поиска по жанру или годам:", e)
        return []



def search_films(
    genre: str = None,
    year_from: int = None,
    year_to: int = None,
    offset: int = 0,
    limit: int = 10
):
    """
    Поиск фильмов:
    - можно указать только жанр,
    - только диапазон года выпуска или сам год,
    - или оба параметра.
    """
    sql = """
        SELECT f.film_id,
               f.title,
               f.description,
               f.release_year,
               c.name AS categories,
               CASE rating
                    WHEN 'G' THEN '0+'
                    WHEN 'PG' THEN '6+'
                    WHEN 'PG-13' THEN '13+'
                    WHEN 'R' THEN '16+'
                    WHEN 'NC-17' THEN '18+'
                    ELSE rating
               END AS rating
        FROM film f
        LEFT JOIN film_category fc ON f.film_id = fc.film_id
        LEFT JOIN category c ON fc.category_id = c.category_id
        WHERE 1=1
    """
    params = []

    # добавляем фильтр по жанру, если задан
    if genre:
        sql += " AND c.name = %s"
        params.append(genre)

    # добавляем фильтр по диапазону года выпуска, если задан хотя бы один
    if year_from is not None and year_to is not None:
        sql += " AND f.release_year BETWEEN %s AND %s"
        params.extend([year_from, year_to])
    elif year_from is not None:
        sql += " AND f.release_year >= %s"
        params.append(year_from)
    elif year_to is not None:
        sql += " AND f.release_year <= %s"
        params.append(year_to)

    sql += """
        GROUP BY f.film_id, f.title, f.release_year
        ORDER BY f.title 
        LIMIT %s OFFSET %s
    """
    params.extend([limit, offset])

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
    except Exception as e:
        print("Ошибка поиска фильмов:", e)
        return []




