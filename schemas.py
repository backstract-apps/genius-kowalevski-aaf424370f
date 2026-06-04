from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookmarks(BaseModel):
    user_id: int
    chapter_id: int
    is_completed: int
    created_at_dt: Optional[Any]=None


class ReadBookmarks(BaseModel):
    user_id: int
    chapter_id: int
    is_completed: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChapterVideos(BaseModel):
    chapter_id: int
    title: str
    youtube_url: str
    channel_name: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChapterVideos(BaseModel):
    chapter_id: int
    title: str
    youtube_url: str
    channel_name: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Chapters(BaseModel):
    subject_id: int
    chapter_number: int
    title: str
    ncert_pdf_url: Optional[str]=None
    notes_content: Optional[str]=None
    notes_pdf_url: Optional[str]=None
    is_published: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChapters(BaseModel):
    subject_id: int
    chapter_number: int
    title: str
    ncert_pdf_url: Optional[str]=None
    notes_content: Optional[str]=None
    notes_pdf_url: Optional[str]=None
    is_published: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    selected_class: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    selected_class: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SearchIndex(BaseModel):
    content_type: str
    chapter_id: Optional[Union[int, float]]=None
    chapter_video_id: Optional[Union[int, float]]=None
    class_number: int
    subject_id: Optional[Union[int, float]]=None
    keyword_text: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSearchIndex(BaseModel):
    content_type: str
    chapter_id: Optional[Union[int, float]]=None
    chapter_video_id: Optional[Union[int, float]]=None
    class_number: int
    subject_id: Optional[Union[int, float]]=None
    keyword_text: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subjects(BaseModel):
    class_number: int
    name: str
    icon_url: Optional[str]=None
    color_badge: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSubjects(BaseModel):
    class_number: int
    name: str
    icon_url: Optional[str]=None
    color_badge: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WatchedVideos(BaseModel):
    user_id: int
    chapter_video_id: int
    watched_at_dt: Optional[Any]=None


class ReadWatchedVideos(BaseModel):
    user_id: int
    chapter_video_id: int
    watched_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostWatchedVideos(BaseModel):
    user_id: int = Field(...)
    chapter_video_id: int = Field(...)
    watched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWatchedVideosId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    chapter_video_id: int = Field(...)
    watched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChapterVideos(BaseModel):
    chapter_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    youtube_url: str = Field(..., max_length=100)
    channel_name: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChapterVideosId(BaseModel):
    id: str = Field(..., max_length=100)
    chapter_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    youtube_url: str = Field(..., max_length=100)
    channel_name: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubjects(BaseModel):
    class_number: int = Field(...)
    name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    color_badge: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    class_number: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    color_badge: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSearchIndex(BaseModel):
    content_type: str = Field(..., max_length=20)
    chapter_id: Optional[Union[int, float]]=None
    chapter_video_id: Optional[Union[int, float]]=None
    class_number: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    keyword_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSearchIndexId(BaseModel):
    id: str = Field(..., max_length=100)
    content_type: str = Field(..., max_length=20)
    chapter_id: Optional[Union[int, float]]=None
    chapter_video_id: Optional[Union[int, float]]=None
    class_number: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    keyword_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChapters(BaseModel):
    subject_id: Union[int, float] = Field(...)
    chapter_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    ncert_pdf_url: Optional[str]=None
    notes_content: Optional[str]=None
    notes_pdf_url: Optional[str]=None
    is_published: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChaptersId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    chapter_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    ncert_pdf_url: Optional[str]=None
    notes_content: Optional[str]=None
    notes_pdf_url: Optional[str]=None
    is_published: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    selected_class: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    selected_class: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookmarks(BaseModel):
    user_id: Union[int, float] = Field(...)
    chapter_id: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    chapter_id: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetWatchedVideosIdQueryParams(BaseModel):
    """Query parameter validation for get_watched_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWatchedVideosIdQueryParams(BaseModel):
    """Query parameter validation for delete_watched_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChapterVideosIdQueryParams(BaseModel):
    """Query parameter validation for get_chapter_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChapterVideosIdQueryParams(BaseModel):
    """Query parameter validation for delete_chapter_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSearchIndexIdQueryParams(BaseModel):
    """Query parameter validation for get_search_index_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSearchIndexIdQueryParams(BaseModel):
    """Query parameter validation for delete_search_index_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChaptersIdQueryParams(BaseModel):
    """Query parameter validation for get_chapters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChaptersIdQueryParams(BaseModel):
    """Query parameter validation for delete_chapters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
