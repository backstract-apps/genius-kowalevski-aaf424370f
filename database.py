

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-cc74cb4afe6f42eaa185f49ab22eb900-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA1NjAxMjgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5MWE3LTVlMDEtN2E1MC05ODcyLTA2MmExMzk4Y2ZhMyJdfSwicnciOnsibnMiOlsiMDE5ZTkxYTctNWUwMS03YTUwLTk4NzItMDYyYTEzOThjZmEzIl19fSwicmlkIjoiZTBiN2YyNWEtZDU4NC00ZDZlLTk2ODItYmQyMjkyNGMyMmZhIn0.nN4i3gu9DtVTfvwb9XryZs7AbItydL7xdg7-JniXt1RUZnALoxjgV5UAs-L6UYqD3pKn-UYca1mOYD2sJPaKDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

