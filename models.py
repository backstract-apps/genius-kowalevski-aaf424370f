from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Bookmarks(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    chapter_id = Column(Integer)
    is_completed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChapterVideos(Base):
    __tablename__ = "chapter_videos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chapter_id = Column(Integer)
    title = Column(String)
    youtube_url = Column(String)
    channel_name = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Chapters(Base):
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer)
    chapter_number = Column(Integer)
    title = Column(String)
    ncert_pdf_url = Column(String, nullable=True)
    notes_content = Column(String, nullable=True)
    notes_pdf_url = Column(String, nullable=True)
    is_published = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    selected_class = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SearchIndex(Base):
    __tablename__ = "search_index"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_type = Column(String)
    chapter_id = Column(Integer, nullable=True)
    chapter_video_id = Column(Integer, nullable=True)
    class_number = Column(Integer)
    subject_id = Column(Integer, nullable=True)
    keyword_text = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subjects(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    class_number = Column(Integer)
    name = Column(String)
    icon_url = Column(String, nullable=True)
    color_badge = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WatchedVideos(Base):
    __tablename__ = "watched_videos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    chapter_video_id = Column(Integer)
    watched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


