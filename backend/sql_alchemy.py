import enum
from typing import List, Optional
from sqlalchemy import (
    create_engine, Column, ForeignKey, Table, Text, Boolean, String, Date, 
    Time, DateTime, Float, Integer, Enum
)
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, mapped_column, relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date

class Base(DeclarativeBase):
    pass



# Tables definition for many-to-many relationships

# Tables definition
class SecondClass(Base):
    __tablename__ = "secondclass"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)

class FirstClass(Base):
    __tablename__ = "firstclass"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    secondclass_id: Mapped[int] = mapped_column(ForeignKey("secondclass.id"), unique=True)


#--- Relationships of the secondclass table
SecondClass.parent: Mapped["FirstClass"] = relationship("FirstClass", back_populates="secondclass", foreign_keys=[FirstClass.secondclass_id])

#--- Relationships of the firstclass table
FirstClass.secondclass: Mapped["SecondClass"] = relationship("SecondClass", back_populates="parent", foreign_keys=[FirstClass.secondclass_id])

# Database connection
DATABASE_URL = "sqlite:///Class_Diagram.db"  # SQLite connection
engine = create_engine(DATABASE_URL, echo=True)

# Create tables in the database
Base.metadata.create_all(engine, checkfirst=True)