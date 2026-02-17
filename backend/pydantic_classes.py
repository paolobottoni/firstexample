from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, field_validator


############################################
# Enumerations are defined here
############################################

############################################
# Classes are defined here
############################################
class SecondClassCreate(BaseModel):
    id: int
    parent: int  # 1:1 Relationship (mandatory)


class FirstClassCreate(BaseModel):
    id: int
    secondclass: int  # 1:1 Relationship (mandatory)


