from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # DB
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/postgres"

    # Ethereum / Node
    ETH_NODE_URL: str = "http://node:8545"
    CHAIN_ID: int = 31337
    PRIVATE_KEY: str = ""        # 0x...
    TOKEN_ADDRESS: str = ""      # 部署后设置
    TOKEN_DECIMALS: int = 6
    ABI_PATH: str = "/app/abi/USDCMock.abi.json"

    # 服务
    POLL_INTERVAL_SECONDS: int = 3

    class Config:
        env_file = "/app/.env"

settings = Settings()
