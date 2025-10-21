from sqlalchemy import Column, Integer, String, Numeric, DateTime, Enum, JSON, ForeignKey
from sqlalchemy.sql import func
from .db import Base
import enum

class DepositStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    minted = "minted"
    failed = "failed"

class MintStatus(str, enum.Enum):
    requested = "requested"
    submitted = "submitted"
    confirmed = "confirmed"
    failed = "failed"

class RedeemStatus(str, enum.Enum):
    requested = "requested"
    submitted = "submitted"
    confirmed = "confirmed"
    completed = "completed"
    failed = "failed"

class WithdrawStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    completed = "completed"
    failed = "failed"

class Deposit(Base):
    __tablename__ = "deposits"
    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False)
    fiat_amount = Column(Numeric, nullable=False)
    status = Column(Enum(DepositStatus), default=DepositStatus.pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    extra_info = Column(JSON, default={})   # 注意：不要用 'metadata' 名称

class Mint(Base):
    __tablename__ = "mints"
    id = Column(Integer, primary_key=True)
    deposit_id = Column(Integer, ForeignKey("deposits.id"), nullable=True)
    to_address = Column(String, nullable=False)
    amount = Column(Numeric, nullable=False)
    tx_hash = Column(String, nullable=True)
    status = Column(Enum(MintStatus), default=MintStatus.requested)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Redeem(Base):
    __tablename__ = "redeems"
    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False)
    from_address = Column(String, nullable=False)
    bank_account = Column(String, nullable=False)
    amount = Column(Numeric, nullable=False)
    status = Column(Enum(RedeemStatus), default=RedeemStatus.requested)
    tx_hash = Column(String)
    admin_id = Column(String)
    admin_address = Column(String)
    approved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TransactionLog(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    tx_hash = Column(String, nullable=True)
    action = Column(String)  # 'mint'|'redeem'|'deposit'
    reference_id = Column(Integer, nullable=True)  # mint_id/redeem_id/deposit_id
    detail = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Withdraw(Base):
    __tablename__ = "withdraws"
    id = Column(Integer, primary_key=True)
    redeem_id = Column(Integer, ForeignKey("redeems.id"), nullable=False)
    user_id = Column(String, nullable=False)  # 添加 user_id 用于直接查询
    amount = Column(Numeric, nullable=False)
    bank_account = Column(String, nullable=False)  # 明确的银行账户字段
    bank_name = Column(String, nullable=True)      # 银行名称
    beneficiary_name = Column(String, nullable=True) # 收款人姓名
    status = Column(Enum(WithdrawStatus), default=WithdrawStatus.pending)
    provider_info = Column(JSON, default={})    # 第三方支付提供商返回数据
    created_at = Column(DateTime(timezone=True), server_default=func.now())