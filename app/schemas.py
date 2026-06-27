from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, example="Rithish")
    email: str = Field(..., example="rithish@example.com")
    password: str = Field(..., min_length=6, example="123456")


class LoginRequest(BaseModel):
    email: str = Field(..., example="rithish@example.com")
    password: str = Field(..., example="123456")


class AddCartRequest(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(..., gt=0)
