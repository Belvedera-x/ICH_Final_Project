import os
import dotenv
from pathlib import Path
from pymysql.cursors import DictCursor


dotenv.load_dotenv(Path('.env'))
dbconfig = {'host': os.environ.get('host'),
            'user': os.environ.get('user'),
            'password': os.environ.get('password'),
            'database': 'sakila',
            'charset': 'utf8',
            'cursorclass': DictCursor,}


MONGO_URI = os.environ.get("MONGO_URI")
MONGO_DB = os.environ.get("MONGO_DB", "ich_edit")
GROUP = os.environ.get("FINAL_PROJECT_GROUP", "250425_ptm")
FULL_NAME = os.environ.get("FINAL_PROJECT_FULLNAME", "Sergii")

PAGE_SIZE = 10