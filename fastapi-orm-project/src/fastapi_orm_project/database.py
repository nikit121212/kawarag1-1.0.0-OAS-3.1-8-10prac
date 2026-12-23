from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "library.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"
# Создание движка БД
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)
# Создание сессии
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()

# Функция для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()