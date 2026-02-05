"""
Copyright (C) 2026, Peter Hagelund.
"""

from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for ORM models."""

    pass


class Person(Base):
    """Person model."""

    __tablename__ = 'person'

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=True)
    first_name: Mapped[str] = mapped_column(nullable=False)
    last_name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=False)
    job_title: Mapped[str] = mapped_column(nullable=False)
    addresses: Mapped[list["Address"]] = relationship(back_populates='person')
    phones: Mapped[list["Phone"]] = relationship(back_populates='person')
    work_experiences: Mapped[list["WorkExperience"]] = relationship(back_populates='person')
    skills: Mapped[list["Skill"]] = relationship(back_populates='person', lazy='joined')


class Address(Base):
    """Address model."""

    __tablename__ = 'address'

    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey('person.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=True)
    type: Mapped[str] = mapped_column(nullable=False)
    street: Mapped[str] = mapped_column(nullable=False)
    zip: Mapped[str] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)
    state: Mapped[str] = mapped_column(nullable=False)
    primary: Mapped[bool] = mapped_column(nullable=False)
    person: Mapped["Person"] = relationship(back_populates='addresses', lazy='joined')


class Phone(Base):
    """Phone model."""

    __tablename__ = 'phone'

    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey('person.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=True)
    type: Mapped[str] = mapped_column(nullable=False)
    number: Mapped[str] = mapped_column(nullable=False)
    primary: Mapped[bool] = mapped_column(nullable=False)
    person: Mapped["Person"] = relationship(back_populates='phones', lazy='joined')


class WorkExperience(Base):
    """Work experience model."""

    __tablename__ = 'work_experience'

    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey('person.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=True)
    employer: Mapped[str] = mapped_column(nullable=False)
    person: Mapped["Person"] = relationship(back_populates='work_experiences', lazy='joined')


class Skill(Base):
    """Skill model."""

    __tablename__ = 'skill'

    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey('person.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=True)
    value: Mapped[str] = mapped_column(nullable=False)
    formatted_value: Mapped[str] = mapped_column(nullable=False)
    person: Mapped["Person"] = relationship(back_populates='skills', lazy='joined')
