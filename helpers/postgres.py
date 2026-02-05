"""
Copyright (C) 2026, Peter Hagelund.
"""

from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.types import TypeDecorator


class TSVector(TypeDecorator):
    impl = TSVECTOR
