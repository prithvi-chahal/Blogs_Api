from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker , declarative_base
from config import settings

DB_URL = settings.DATABASE_URL

if DB_URL is None:
    raise RuntimeError("DATABASE_URL is not configured")

engine = create_engine(DB_URL)

SessionLocal = sessionmaker(bind=engine)

Base  = declarative_base()










