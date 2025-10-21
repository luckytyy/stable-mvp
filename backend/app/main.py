from fastapi import FastAPI
from .api import router
from .db import engine, Base
import asyncio
# from .worker import start_worker
from app.routers import  redeem_router
# from .services.redeem_confirm_services import confirm_redeem_signatures
from .routers import withdraw_router, webhook_router  # newly added
from fastapi.middleware.cors import CORSMiddleware

# 允许前端 origin（开发阶段可暂时允许所有）
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    # 如果需要局域网访问可加：
    "http://172.31.20.172:5173",
    "http://10.0.15.6:5173",
    # 或临时允许所有 origin（开发用）
    "*",
]

app = FastAPI(title="USDC Mock Platform")

app.include_router(router)
app.include_router(redeem_router.router)

# include new routers
app.include_router(withdraw_router.router)
app.include_router(webhook_router.router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # 生产请不要使用 ["*"]
    allow_credentials=True,
    allow_methods=["*"],        # 允许 GET,POST,OPTIONS,...
    allow_headers=["*"],        # 允许 Content-Type, Authorization...
)

@app.on_event("startup")
async def startup_event():
    # create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # start worker
    # asyncio.create_task(start_worker())
    # asyncio.create_task(confirm_redeem_signatures())

