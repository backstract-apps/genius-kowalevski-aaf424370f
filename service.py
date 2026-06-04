from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """aaHoUbE6UVk9NkAsuS-WSdBweQqZW1RTHswdql_OhcY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_chapter_videos(
    request: Request,
    db: Session,
):

    query = db.query(models.ChapterVideos)

    chapter_videos_all = query.all()
    chapter_videos_all = (
        [new_data.to_dict() for new_data in chapter_videos_all]
        if chapter_videos_all
        else chapter_videos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_videos_all": chapter_videos_all},
    }
    return res


async def get_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.Subjects)

    subjects_all = query.all()
    subjects_all = (
        [new_data.to_dict() for new_data in subjects_all]
        if subjects_all
        else subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_all": subjects_all},
    }
    return res


async def get_watched_videos(
    request: Request,
    db: Session,
):

    query = db.query(models.WatchedVideos)

    watched_videos_all = query.all()
    watched_videos_all = (
        [new_data.to_dict() for new_data in watched_videos_all]
        if watched_videos_all
        else watched_videos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watched_videos_all": watched_videos_all},
    }
    return res


async def get_watched_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WatchedVideos)
    query = query.filter(and_(models.WatchedVideos.id == id))

    watched_videos_one = query.first()

    watched_videos_one = (
        (
            watched_videos_one.to_dict()
            if hasattr(watched_videos_one, "to_dict")
            else vars(watched_videos_one)
        )
        if watched_videos_one
        else watched_videos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watched_videos_one": watched_videos_one},
    }
    return res


async def post_watched_videos(
    request: Request,
    db: Session,
    raw_data: schemas.PostWatchedVideos,
):
    user_id: Union[int, float] = raw_data.user_id
    chapter_video_id: Union[int, float] = raw_data.chapter_video_id
    watched_at_dt: str = convert_to_datetime(raw_data.watched_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "watched_at_dt": watched_at_dt,
        "chapter_video_id": chapter_video_id,
    }
    new_watched_videos = models.WatchedVideos(**record_to_be_added)
    db.add(new_watched_videos)
    db.commit()
    db.refresh(new_watched_videos)
    watched_videos_inserted_record = new_watched_videos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watched_videos_inserted_record": watched_videos_inserted_record},
    }
    return res


async def put_watched_videos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWatchedVideosId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    chapter_video_id: Union[int, float] = raw_data.chapter_video_id
    watched_at_dt: str = convert_to_datetime(raw_data.watched_at_dt)

    query = db.query(models.WatchedVideos)
    query = query.filter(and_(models.WatchedVideos.id == id))
    watched_videos_edited_record = query.first()

    if watched_videos_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "watched_at_dt": watched_at_dt,
            "chapter_video_id": chapter_video_id,
        }.items():
            setattr(watched_videos_edited_record, key, value)

        db.commit()

        db.refresh(watched_videos_edited_record)

        watched_videos_edited_record = (
            watched_videos_edited_record.to_dict()
            if hasattr(watched_videos_edited_record, "to_dict")
            else vars(watched_videos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watched_videos_edited_record": watched_videos_edited_record},
    }
    return res


async def delete_watched_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WatchedVideos)
    query = query.filter(and_(models.WatchedVideos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        watched_videos_deleted = record_to_delete.to_dict()
    else:
        watched_videos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watched_videos_deleted": watched_videos_deleted},
    }
    return res


async def get_chapter_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChapterVideos)
    query = query.filter(and_(models.ChapterVideos.id == id))

    chapter_videos_one = query.first()

    chapter_videos_one = (
        (
            chapter_videos_one.to_dict()
            if hasattr(chapter_videos_one, "to_dict")
            else vars(chapter_videos_one)
        )
        if chapter_videos_one
        else chapter_videos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_videos_one": chapter_videos_one},
    }
    return res


async def post_chapter_videos(
    request: Request,
    db: Session,
    raw_data: schemas.PostChapterVideos,
):
    chapter_id: Union[int, float] = raw_data.chapter_id
    title: str = raw_data.title
    youtube_url: str = raw_data.youtube_url
    channel_name: str = raw_data.channel_name
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "chapter_id": chapter_id,
        "sort_order": sort_order,
        "youtube_url": youtube_url,
        "channel_name": channel_name,
        "created_at_dt": created_at_dt,
    }
    new_chapter_videos = models.ChapterVideos(**record_to_be_added)
    db.add(new_chapter_videos)
    db.commit()
    db.refresh(new_chapter_videos)
    chapter_videos_inserted_record = new_chapter_videos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_videos_inserted_record": chapter_videos_inserted_record},
    }
    return res


async def put_chapter_videos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChapterVideosId,
):
    id: str = raw_data.id
    chapter_id: Union[int, float] = raw_data.chapter_id
    title: str = raw_data.title
    youtube_url: str = raw_data.youtube_url
    channel_name: str = raw_data.channel_name
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChapterVideos)
    query = query.filter(and_(models.ChapterVideos.id == id))
    chapter_videos_edited_record = query.first()

    if chapter_videos_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "chapter_id": chapter_id,
            "sort_order": sort_order,
            "youtube_url": youtube_url,
            "channel_name": channel_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(chapter_videos_edited_record, key, value)

        db.commit()

        db.refresh(chapter_videos_edited_record)

        chapter_videos_edited_record = (
            chapter_videos_edited_record.to_dict()
            if hasattr(chapter_videos_edited_record, "to_dict")
            else vars(chapter_videos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_videos_edited_record": chapter_videos_edited_record},
    }
    return res


async def delete_chapter_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChapterVideos)
    query = query.filter(and_(models.ChapterVideos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chapter_videos_deleted = record_to_delete.to_dict()
    else:
        chapter_videos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_videos_deleted": chapter_videos_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """aaHoUbE6UVk9NkAsuS-WSdBweQqZW1RTHswdql_OhcY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    subjects_one = query.first()

    subjects_one = (
        (
            subjects_one.to_dict()
            if hasattr(subjects_one, "to_dict")
            else vars(subjects_one)
        )
        if subjects_one
        else subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_one": subjects_one},
    }
    return res


async def post_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjects,
):
    class_number: Union[int, float] = raw_data.class_number
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    color_badge: str = raw_data.color_badge
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "icon_url": icon_url,
        "color_badge": color_badge,
        "class_number": class_number,
        "created_at_dt": created_at_dt,
    }
    new_subjects = models.Subjects(**record_to_be_added)
    db.add(new_subjects)
    db.commit()
    db.refresh(new_subjects)
    subjects_inserted_record = new_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_inserted_record": subjects_inserted_record},
    }
    return res


async def put_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectsId,
):
    id: str = raw_data.id
    class_number: Union[int, float] = raw_data.class_number
    name: str = raw_data.name
    icon_url: str = raw_data.icon_url
    color_badge: str = raw_data.color_badge
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))
    subjects_edited_record = query.first()

    if subjects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "icon_url": icon_url,
            "color_badge": color_badge,
            "class_number": class_number,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(subjects_edited_record, key, value)

        db.commit()

        db.refresh(subjects_edited_record)

        subjects_edited_record = (
            subjects_edited_record.to_dict()
            if hasattr(subjects_edited_record, "to_dict")
            else vars(subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_edited_record": subjects_edited_record},
    }
    return res


async def delete_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subjects_deleted = record_to_delete.to_dict()
    else:
        subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_deleted": subjects_deleted},
    }
    return res


async def get_search_index(
    request: Request,
    db: Session,
):

    query = db.query(models.SearchIndex)

    search_index_all = query.all()
    search_index_all = (
        [new_data.to_dict() for new_data in search_index_all]
        if search_index_all
        else search_index_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_index_all": search_index_all},
    }
    return res


async def get_search_index_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchIndex)
    query = query.filter(and_(models.SearchIndex.id == id))

    search_index_one = query.first()

    search_index_one = (
        (
            search_index_one.to_dict()
            if hasattr(search_index_one, "to_dict")
            else vars(search_index_one)
        )
        if search_index_one
        else search_index_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_index_one": search_index_one},
    }
    return res


async def post_search_index(
    request: Request,
    db: Session,
    raw_data: schemas.PostSearchIndex,
):
    content_type: str = raw_data.content_type
    chapter_id: Union[int, float] = raw_data.chapter_id
    chapter_video_id: Union[int, float] = raw_data.chapter_video_id
    class_number: Union[int, float] = raw_data.class_number
    subject_id: Union[int, float] = raw_data.subject_id
    keyword_text: str = raw_data.keyword_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "chapter_id": chapter_id,
        "subject_id": subject_id,
        "class_number": class_number,
        "content_type": content_type,
        "keyword_text": keyword_text,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "chapter_video_id": chapter_video_id,
    }
    new_search_index = models.SearchIndex(**record_to_be_added)
    db.add(new_search_index)
    db.commit()
    db.refresh(new_search_index)
    search_index_inserted_record = new_search_index.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_index_inserted_record": search_index_inserted_record},
    }
    return res


async def put_search_index_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSearchIndexId,
):
    id: str = raw_data.id
    content_type: str = raw_data.content_type
    chapter_id: Union[int, float] = raw_data.chapter_id
    chapter_video_id: Union[int, float] = raw_data.chapter_video_id
    class_number: Union[int, float] = raw_data.class_number
    subject_id: Union[int, float] = raw_data.subject_id
    keyword_text: str = raw_data.keyword_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SearchIndex)
    query = query.filter(and_(models.SearchIndex.id == id))
    search_index_edited_record = query.first()

    if search_index_edited_record:
        for key, value in {
            "id": id,
            "chapter_id": chapter_id,
            "subject_id": subject_id,
            "class_number": class_number,
            "content_type": content_type,
            "keyword_text": keyword_text,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "chapter_video_id": chapter_video_id,
        }.items():
            setattr(search_index_edited_record, key, value)

        db.commit()

        db.refresh(search_index_edited_record)

        search_index_edited_record = (
            search_index_edited_record.to_dict()
            if hasattr(search_index_edited_record, "to_dict")
            else vars(search_index_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_index_edited_record": search_index_edited_record},
    }
    return res


async def delete_search_index_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchIndex)
    query = query.filter(and_(models.SearchIndex.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        search_index_deleted = record_to_delete.to_dict()
    else:
        search_index_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_index_deleted": search_index_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_chapters(
    request: Request,
    db: Session,
):

    query = db.query(models.Chapters)

    chapters_all = query.all()
    chapters_all = (
        [new_data.to_dict() for new_data in chapters_all]
        if chapters_all
        else chapters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapters_all": chapters_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_chapters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chapters)
    query = query.filter(and_(models.Chapters.id == id))

    chapters_one = query.first()

    chapters_one = (
        (
            chapters_one.to_dict()
            if hasattr(chapters_one, "to_dict")
            else vars(chapters_one)
        )
        if chapters_one
        else chapters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapters_one": chapters_one},
    }
    return res


async def post_chapters(
    request: Request,
    db: Session,
    raw_data: schemas.PostChapters,
):
    subject_id: Union[int, float] = raw_data.subject_id
    chapter_number: Union[int, float] = raw_data.chapter_number
    title: str = raw_data.title
    ncert_pdf_url: str = raw_data.ncert_pdf_url
    notes_content: str = raw_data.notes_content
    notes_pdf_url: str = raw_data.notes_pdf_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "subject_id": subject_id,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "ncert_pdf_url": ncert_pdf_url,
        "notes_content": notes_content,
        "notes_pdf_url": notes_pdf_url,
        "updated_at_dt": updated_at_dt,
        "chapter_number": chapter_number,
    }
    new_chapters = models.Chapters(**record_to_be_added)
    db.add(new_chapters)
    db.commit()
    db.refresh(new_chapters)
    chapters_inserted_record = new_chapters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapters_inserted_record": chapters_inserted_record},
    }
    return res


async def put_chapters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChaptersId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    chapter_number: Union[int, float] = raw_data.chapter_number
    title: str = raw_data.title
    ncert_pdf_url: str = raw_data.ncert_pdf_url
    notes_content: str = raw_data.notes_content
    notes_pdf_url: str = raw_data.notes_pdf_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Chapters)
    query = query.filter(and_(models.Chapters.id == id))
    chapters_edited_record = query.first()

    if chapters_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "subject_id": subject_id,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "ncert_pdf_url": ncert_pdf_url,
            "notes_content": notes_content,
            "notes_pdf_url": notes_pdf_url,
            "updated_at_dt": updated_at_dt,
            "chapter_number": chapter_number,
        }.items():
            setattr(chapters_edited_record, key, value)

        db.commit()

        db.refresh(chapters_edited_record)

        chapters_edited_record = (
            chapters_edited_record.to_dict()
            if hasattr(chapters_edited_record, "to_dict")
            else vars(chapters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapters_edited_record": chapters_edited_record},
    }
    return res


async def delete_chapters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chapters)
    query = query.filter(and_(models.Chapters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chapters_deleted = record_to_delete.to_dict()
    else:
        chapters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapters_deleted": chapters_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    selected_class: Union[int, float] = raw_data.selected_class
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "selected_class": selected_class,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    selected_class: Union[int, float] = raw_data.selected_class
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "selected_class": selected_class,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookmarks)

    bookmarks_all = query.all()
    bookmarks_all = (
        [new_data.to_dict() for new_data in bookmarks_all]
        if bookmarks_all
        else bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_all": bookmarks_all},
    }
    return res


async def get_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    bookmarks_one = query.first()

    bookmarks_one = (
        (
            bookmarks_one.to_dict()
            if hasattr(bookmarks_one, "to_dict")
            else vars(bookmarks_one)
        )
        if bookmarks_one
        else bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_one": bookmarks_one},
    }
    return res


async def post_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookmarks,
):
    user_id: Union[int, float] = raw_data.user_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "chapter_id": chapter_id,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
    }
    new_bookmarks = models.Bookmarks(**record_to_be_added)
    db.add(new_bookmarks)
    db.commit()
    db.refresh(new_bookmarks)
    bookmarks_inserted_record = new_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_inserted_record": bookmarks_inserted_record},
    }
    return res


async def put_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookmarksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))
    bookmarks_edited_record = query.first()

    if bookmarks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "chapter_id": chapter_id,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(bookmarks_edited_record)

        bookmarks_edited_record = (
            bookmarks_edited_record.to_dict()
            if hasattr(bookmarks_edited_record, "to_dict")
            else vars(bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_edited_record": bookmarks_edited_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYXNndWxsYS52ZWRhbnRAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYzdjNWZjOGM1NDNjNGNhMTlmZGJiN2IxZDI3OTFiM2EiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiVmVkYW50TWFodXJlIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMTY0OTUzLCAiZXhwaXJ5X3RpbWUiOiAxNzgxMTY0OTUzfaEkHl9KnBZNxu0ov77gD9bLp_ndMigVwWSyJ9h3uvOCA1j4iPePSsWyIbiM12GNYt9cjQxhuKJmEAiXS8dp7wY",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_cc74cb4afe6f42eaa185f49ab22eb900",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookmarks_deleted = record_to_delete.to_dict()
    else:
        bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_deleted": bookmarks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """aaHoUbE6UVk9NkAsuS-WSdBweQqZW1RTHswdql_OhcY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
