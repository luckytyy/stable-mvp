from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional
from enum import Enum
from datetime import datetime

class DepositCreate(BaseModel):
    user_id: str
    fiat_amount: Decimal
    to_address: str

class DepositOut(BaseModel):
    id: int
    user_id: str
    fiat_amount: Decimal
    currency: str
    status: str

class MintRequest(BaseModel):
    admin_address: str
    to_address: str
    amount: Decimal
    timestamp: int
    signature: str

class RedeemRequest(BaseModel):
    user_id: str = Field(..., description="用户ID")
    from_address: str = Field(..., description="钱包地址")
    bank_account: str = Field(..., description="发起burn操作的钱包地址")
    amount: Decimal = Field(..., description="赎回数量")


class RedeemStatusEnum(str, Enum):
    requested = "requested"
    processed = "processed"
    completed = "completed"
    failed = "failed"


class RedeemCreate(BaseModel):
    user_id: str = Field(..., description="用户ID")
    from_address: str = Field(..., description="发起burn操作的钱包地址")
    amount: Decimal = Field(..., description="赎回数量")


class RedeemResponse(BaseModel):
    id: int
    user_id: str
    from_address: str
    bank_account: str
    amount: Decimal
    status: str
    tx_hash: Optional[str]
    admin_id: Optional[str]
    admin_address: Optional[str]
    approved_at: Optional[datetime]
    created_at: datetime

    class Config:
        orm_mode = True

class RedeemApproveRequest(BaseModel):
    admin_id: str
    admin_address: str


class WithdrawRequest(BaseModel):
    redeem_id: int = Field(..., description="关联的赎回记录ID")
    bank_account: str = Field(..., description="银行账号")
    bank_name: Optional[str] = Field(None, description="银行名称")
    beneficiary_name: Optional[str] = Field(None, description="收款人姓名")
    amount: Decimal = Field(..., description="提现金额")

class WithdrawResponse(BaseModel):
    id: int = Field(..., alias="withdraw_id")
    status: str
    amount: Decimal
    bank_account: str
    bank_name: Optional[str] = None
    beneficiary_name: Optional[str] = None
    created_at: datetime

    class Config:
        orm_mode = True
        allow_population_by_field_name = True