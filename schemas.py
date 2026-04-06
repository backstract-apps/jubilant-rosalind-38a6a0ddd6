from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: str
    password_hash: str
    phone: Optional[str]=None
    created_at: Optional[datetime.time]=None


class ReadUsers(BaseModel):
    email: str
    password_hash: str
    phone: Optional[str]=None
    created_at: Optional[datetime.time]=None
    class Config:
        from_attributes = True


class MaysonPlatformAuth(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    is_verified: Optional[str]=None
    created_at: Optional[datetime.time]=None


class ReadMaysonPlatformAuth(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    is_verified: Optional[str]=None
    created_at: Optional[datetime.time]=None
    class Config:
        from_attributes = True


class MaysonPlatformAuthOtp(BaseModel):
    email: Optional[str]=None
    otp: Optional[str]=None
    validity: Optional[str]=None
    created_at: Optional[datetime.time]=None


class ReadMaysonPlatformAuthOtp(BaseModel):
    email: Optional[str]=None
    otp: Optional[str]=None
    validity: Optional[str]=None
    created_at: Optional[datetime.time]=None
    class Config:
        from_attributes = True




class PostSms(BaseModel):
    account_sid: str = Field(..., max_length=100)
    auth_key: str = Field(..., max_length=100)
    from_number: str = Field(..., max_length=100)
    to_number: str = Field(..., max_length=100)
    body: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAiagent(BaseModel):
    systemprompt: str = Field(..., max_length=100)
    userprompt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSendemail(BaseModel):
    server: str = Field(..., max_length=100)
    port: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)
    from_add: str = Field(..., max_length=100)
    to_add: str = Field(..., max_length=100)
    subject: str = Field(..., max_length=100)
    body: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSendemail1(BaseModel):
    from_add: str = Field(..., max_length=100)
    to_add: str = Field(..., max_length=100)
    subject: str = Field(..., max_length=100)
    body: str = Field(..., max_length=100)
    apikey: str = Field(..., max_length=100)

    class Config:
        from_attributes = True

