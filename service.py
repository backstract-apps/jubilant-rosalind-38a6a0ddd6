from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
from twilio.rest import Client
from agents import RunConfig, ModelSettings, InputGuardrail, OutputGuardrail
from agent_manager import (
    AgentManager,
    get_provider_client,
    MaysonAgentModelProvider,
    run_agent_query,
    AgentBaseDto,
    create_agent,
    guardrail_pii,
    guardrail_profanity,
    guardrail_length,
    guardrail_violence,
    guardrail_latency,
    tool_scraper,
    tool_reader,
    tool_weather,
    tool_summarize,
    tool_checker,
    tool_csv,
)
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail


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


async def post_sms(
    request: Request,
    db: Session,
    raw_data: schemas.PostSms,
):
    account_sid: str = raw_data.account_sid
    auth_key: str = raw_data.auth_key
    from_number: str = raw_data.from_number
    to_number: str = raw_data.to_number
    body: str = raw_data.body

    # Send SMS Working

    client = Client(account_sid, auth_key)
    message = client.messages.create(body=body, from_=from_number, to=to_number)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {},
    }
    return res


async def post_aiagent(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiagent,
):
    systemprompt: str = raw_data.systemprompt
    userprompt: str = raw_data.userprompt

    client = get_provider_client(
        api_provider="openrouter",
        api_key=os.getenv("key_dd546e46985c425a8fa830f0b605e342"),
    )
    print("client:", client)

    provider = MaysonAgentModelProvider(client)
    print("provider:", provider)

    run_config = RunConfig(
        model="""google/gemini-2.0-flash-001""",
        model_provider=provider,
        model_settings=ModelSettings(temperature=0.7),
    )
    print("run_config:", run_config)
    manager = AgentManager()
    AgentManager.configure(client)
    print("manager:", manager)
    myagent_agent = manager.get_or_create(
        dto=AgentBaseDto(
            agent_name="""myagent""",
            agent_description="",
            model_name="""google/gemini-2.0-flash-001""",
            system_prompt=systemprompt,
            temperature=0.7,
            input_guardrails=[InputGuardrail(guardrail_function=guardrail_profanity)],
            output_guardrails=[OutputGuardrail(guardrail_function=guardrail_profanity)],
            tools=[],
        )
    )
    print("agent:", myagent_agent)

    try:
        agent_response = await asyncio.wait_for(
            run_agent_query(
                agent=myagent_agent, query=userprompt, run_config=run_config
            ),
            timeout=120,  # 2 minutes
        )
    except asyncio.TimeoutError:
        return {
            "status": 504,
            "message": "Agent timed out after 2 minutes.",
            "data": {"response": None},
        }
    print("return_variable_name", agent_response)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"agent_response": agent_response},
    }
    return res


async def post_sendemail(
    request: Request,
    db: Session,
    raw_data: schemas.PostSendemail,
):
    server: str = raw_data.server
    port: str = raw_data.port
    email: str = raw_data.email
    password: str = raw_data.password
    from_add: str = raw_data.from_add
    to_add: str = raw_data.to_add
    subject: str = raw_data.subject
    body: str = raw_data.body

    # Send Email

    msg = MIMEMultipart()
    msg["From"] = from_add
    msg["To"] = to_add
    msg["Subject"] = subject
    body = body
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP(server, port)
    server.starttls()
    server.login(email, password)
    server.sendmail(from_add, to_add, msg.as_string())
    server.quit()

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {},
    }
    return res


async def post_sendemail1(
    request: Request,
    db: Session,
    raw_data: schemas.PostSendemail1,
):
    from_add: str = raw_data.from_add
    to_add: str = raw_data.to_add
    subject: str = raw_data.subject
    body: str = raw_data.body
    apikey: str = raw_data.apikey

    message = Mail(
        from_email=from_add,
        to_emails=to_add,
        subject=subject,
        html_content=body,
    )
    sg = SendGridAPIClient(api_key=apikey)
    response = sg.send(message)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {},
    }
    return res
