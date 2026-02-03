from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text, Interval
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




class Attendance(Base):
    __tablename__ = "attendance"

    attendance_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    check_in = Column(DateTime, autoincrement=True, server_default=text("now()"))
    check_out = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))


class Users(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, autoincrement=True)
    email = Column(String, autoincrement=True)
    password = Column(String, autoincrement=True)
    role = Column(String, nullable=True, autoincrement=True)
    phone = Column(String, nullable=True, autoincrement=True)
    join_date = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))
    created_at = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))


class MaysonRequestLogger(Base):
    __tablename__ = "mayson_request_logger"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ts_utc = Column(DateTime, autoincrement=True, server_default=text("now()"))
    method = Column(Text, nullable=True, autoincrement=True)
    path = Column(Text, nullable=True, autoincrement=True)
    status_code = Column(Integer, nullable=True)
    duration_ms = Column(Float, nullable=True, autoincrement=True)
    client_ip = Column(Text, nullable=True, autoincrement=True)
    user_agent = Column(Text, nullable=True, autoincrement=True)
    content_length = Column(Integer, nullable=True)
    query_params = Column(Text, nullable=True, autoincrement=True)
    style = Column(Text, nullable=True, autoincrement=True)
    message = Column(Text, nullable=True, autoincrement=True)


class MemberWorkouts(Base):
    __tablename__ = "member_workouts"

    member_workout_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    workout_id = Column(Integer)
    assigned_date = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))


class Workouts(Base):
    __tablename__ = "workouts"

    workout_id = Column(Integer, primary_key=True, autoincrement=True)
    trainer_id = Column(Integer)
    workout_name = Column(String, autoincrement=True)
    description = Column(Text, nullable=True, autoincrement=True)
    duration_minutes = Column(Integer, nullable=True)


class Trainers(Base):
    __tablename__ = "trainers"

    trainer_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    specialization = Column(String, nullable=True, autoincrement=True)
    experience_years = Column(Integer, nullable=True)


class MembershipPlans(Base):
    __tablename__ = "membership_plans"

    plan_id = Column(Integer, primary_key=True, autoincrement=True)
    plan_name = Column(String, autoincrement=True)
    duration_months = Column(Integer)
    price = Column(String, autoincrement=True)
    created_at = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))


class Memberships(Base):
    __tablename__ = "memberships"

    membership_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan_id = Column(Integer)
    start_date = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))
    end_date = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))
    status = Column(String, nullable=True, autoincrement=True)


class Payments(Base):
    __tablename__ = "payments"

    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    membership_id = Column(Integer)
    amount = Column(String, autoincrement=True)
    payment_date = Column(DateTime, nullable=True, autoincrement=True, server_default=text("now()"))
    payment_method = Column(String, nullable=True, autoincrement=True)


