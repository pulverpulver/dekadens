
from dotenv import load_dotenv
from pathlib import Path
import os, uuid
from datetime import datetime, timezone, timedelta

import bcrypt
import jwt
from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

MONGO_URL = os.environ["MONGO_URL"]
DB_NAME = os.environ["DB_NAME"]
JWT_SECRET = os.environ["JWT_SECRET"]

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

app = FastAPI()
router = APIRouter(prefix="/api")
auth = HTTPBearer()

def hash_pw(p): return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()
def verify_pw(p,h): return bcrypt.checkpw(p.encode(), h.encode())

def token(uid):
    return jwt.encode(
        {"sub": uid, "exp": datetime.now(timezone.utc)+timedelta(days=7)},
        JWT_SECRET,
        algorithm="HS256"
    )

class Auth(BaseModel):
    username:str
    password:str

@router.post("/auth/register")
async def register(a:Auth):
    u = {"id": str(uuid.uuid4()), "username": a.username, "password": hash_pw(a.password)}
    await db.users.insert_one(u)
    return {"token": token(u["id"]), "user": {"id": u["id"], "username": u["username"]}}

@router.post("/auth/login")
async def login(a:Auth):
    u = await db.users.find_one({"username": a.username})
    if not u or not verify_pw(a.password, u["password"]):
        raise HTTPException(401, "bad creds")
    return {"token": token(u["id"]), "user": {"id": u["id"], "username": u["username"]}}

app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
