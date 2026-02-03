from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    from fastapi import HTTPException

    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail=f"Improper format in datetime: {date_string}",
                )
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            pass

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        raise HTTPException(
            status_code=422,
            detail=f"Improper format in datetime: {date_string}. Expected YYYY-MM-DD or DD-MM-YYYY",
        )


async def get_member_workouts(request: Request, db: Session):

    query = db.query(models.MemberWorkouts)

    member_workouts_all = query.all()
    member_workouts_all = (
        [new_data.to_dict() for new_data in member_workouts_all]
        if member_workouts_all
        else member_workouts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"member_workouts_all": member_workouts_all},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    name: str = raw_data.name
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    phone: str = raw_data.phone
    join_date: str = convert_to_datetime(raw_data.join_date)
    created_at: datetime.datetime = raw_data.created_at

    record_to_be_added = {
        "name": "name",
        "role": "role",
        "email": "email",
        "phone": "phone",
        "password": "password",
        "join_date": "join_date",
        "created_at": "created_at",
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


async def put_users_user_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersUserId,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    phone: str = raw_data.phone
    join_date: str = convert_to_datetime(raw_data.join_date)
    created_at: datetime.datetime = raw_data.created_at

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "name": name,
            "role": role,
            "email": email,
            "phone": phone,
            "user_id": user_id,
            "password": password,
            "join_date": join_date,
            "created_at": created_at,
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


async def delete_users_user_id(
    request: Request, db: Session, user_id: Union[int, float]
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))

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


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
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

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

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

    import datetime
    import jwt

    secret_key = """-----BEGIN PUBLIC KEY-----
MIICIjANBgkqhkiG9w0BAQEFAAOCAg8AMIICCgKCAgEAsMIex87+BaYlzzKTtAkz
yacY6z1e5/HH8GKK6b34LPNOnDML7jk65IpOkq5KuIFh4NZG4vROTHhJP82yyquA
mh178PNdjSRbAQD3Lssy4oXdAEH7kRjCCbZYMo2S8vBGY+yVBRNFVl/FEYTVi3mv
b4lE7YT5eEFNLpmgohlOaAdkDSpVbEDaBRp5Gr1Yab4KPbPA42a05xMQo+2ncC1l
EH15Tt31V8QcV92XxxRDT9n57O5/ChXNiK7BYbG9ib4/T4WsdPLIJDjOmjheWsOE
rU5a+3oGo0K6zJ3BVqVgfCzgK7vnQRyfP6OmZqPJl62/fg2UA88EHJDnAQQa/l1R
qFF7rcD7zsypu1zqyoUOifK8CZ30ofZ+nLQZzD3u6oXGyrcfT/eWFigeQnMZYHud
552CHpic6ifKO3j1R1h4wjX4RygQJpchfaDdV9Iri9HEERB27UFoRGXgwWrIggza
ZAiPREonxoceOCOttCIQFIvD8ismrjD6u3chu+JnydiEZCx6bUnDDK7/XgO2nDCv
Y33ffJpvO+pgg4eQ5spC9jhTah5XkOawNc0tH/LX4XZuxCy7BxvAh/htLAiPPMoE
loCvOuCSjpOBs/3uq48q9iRZYghAkNf/q7cMiPUZugEJt98A9aiftWegP6KddlR3
wYsq2s+zupMLpG2gOeOKekMCAwEAAQ==
-----END PUBLIC KEY-----
"""
    bs_jwt_payload = {
        "exp": int(datetime.datetime.now(datetime.timezone.utc).timestamp() + 43200),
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


async def get_member_workouts_member_workout_id(
    request: Request, db: Session, member_workout_id: Union[int, float]
):

    query = db.query(models.MemberWorkouts)
    query = query.filter(
        and_(models.MemberWorkouts.member_workout_id == member_workout_id)
    )

    member_workouts_one = query.first()

    member_workouts_one = (
        (
            member_workouts_one.to_dict()
            if hasattr(member_workouts_one, "to_dict")
            else vars(member_workouts_one)
        )
        if member_workouts_one
        else member_workouts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"member_workouts_one": member_workouts_one},
    }
    return res


async def put_member_workouts_member_workout_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMemberWorkoutsMemberWorkoutId,
):
    member_workout_id: Union[int, float] = raw_data.member_workout_id
    user_id: Union[int, float] = raw_data.user_id
    workout_id: Union[int, float] = raw_data.workout_id
    assigned_date: str = convert_to_datetime(raw_data.assigned_date)

    query = db.query(models.MemberWorkouts)
    query = query.filter(
        and_(models.MemberWorkouts.member_workout_id == member_workout_id)
    )
    member_workouts_edited_record = query.first()

    if member_workouts_edited_record:
        for key, value in {
            "user_id": user_id,
            "workout_id": workout_id,
            "assigned_date": assigned_date,
            "member_workout_id": member_workout_id,
        }.items():
            setattr(member_workouts_edited_record, key, value)

        db.commit()

        db.refresh(member_workouts_edited_record)

        member_workouts_edited_record = (
            member_workouts_edited_record.to_dict()
            if hasattr(member_workouts_edited_record, "to_dict")
            else vars(member_workouts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"member_workouts_edited_record": member_workouts_edited_record},
    }
    return res


async def get_users_user_id(request: Request, db: Session, user_id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))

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


async def post_member_workouts(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemberWorkouts,
):
    user_id: Union[int, float] = raw_data.user_id
    workout_id: Union[int, float] = raw_data.workout_id
    assigned_date: str = convert_to_datetime(raw_data.assigned_date)

    record_to_be_added = {
        "user_id": "user_id",
        "workout_id": "workout_id",
        "assigned_date": "assigned_date",
    }
    new_member_workouts = models.MemberWorkouts(**record_to_be_added)
    db.add(new_member_workouts)
    db.commit()
    db.refresh(new_member_workouts)
    member_workouts_inserted_record = new_member_workouts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"member_workouts_inserted_record": member_workouts_inserted_record},
    }
    return res


async def delete_member_workouts_member_workout_id(
    request: Request, db: Session, member_workout_id: Union[int, float]
):

    query = db.query(models.MemberWorkouts)
    query = query.filter(
        and_(models.MemberWorkouts.member_workout_id == member_workout_id)
    )

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        member_workouts_deleted = record_to_delete.to_dict()
    else:
        member_workouts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"member_workouts_deleted": member_workouts_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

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

    record_to_be_added = {"email": "email", "password": "encrypt_pass"}
    new_mayson_platform_auth = models.MaysonPlatformAuth(**record_to_be_added)
    db.add(new_mayson_platform_auth)
    db.commit()
    db.refresh(new_mayson_platform_auth)
    post_user_record = new_mayson_platform_auth.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
