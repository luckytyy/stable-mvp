# 数据库模式与模型文档

## 概述

Stable-MVP 系统使用 PostgreSQL 数据库存储业务数据，包括用户存款、代币铸造、赎回申请和提现记录等。数据库设计遵循关系型数据库规范化原则，确保数据一致性和完整性。

## 数据库表结构

### 1. deposits 表（存款记录）

存储用户法币存款信息。

| 字段名 | 类型 | 约束 | 描述 |
|-------|------|------|------|
| id | Integer | Primary Key, Auto Increment | 记录唯一标识 |
| user_id | String | Not Null | 用户标识 |
| fiat_amount | Numeric | Not Null | 法币金额 |
| status | Enum | Not Null, Default 'pending' | 状态 (pending, confirmed, minted, failed) |
| created_at | DateTime | Not Null, Default Now() | 创建时间 |
| extra_info | JSON | Not Null, Default {} | 扩展信息（如目标地址） |

**索引**：
- 主键索引：id
- 用户索引：user_id

### 2. mints 表（铸造记录）

存储代币铸造信息。

| 字段名 | 类型 | 约束 | 描述 |
|-------|------|------|------|
| id | Integer | Primary Key, Auto Increment | 记录唯一标识 |
| deposit_id | Integer | Foreign Key (deposits.id) | 关联的存款记录 |
| to_address | String | Not Null | 接收代币的地址 |
| amount | Numeric | Not Null | 铸造数量 |
| tx_hash | String | Nullable | 交易哈希 |
| status | Enum | Not Null, Default 'requested' | 状态 (requested, submitted, confirmed, failed) |
| created_at | DateTime | Not Null, Default Now() | 创建时间 |

**索引**：
- 主键索引：id
- 外键索引：deposit_id
- 地址索引：to_address

### 3. redeems 表（赎回记录）

存储用户代币赎回申请信息。

| 字段名 | 类型 | 约束 | 描述 |
|-------|------|------|------|
| id | Integer | Primary Key, Auto Increment | 记录唯一标识 |
| user_id | String | Not Null | 用户标识 |
| from_address | String | Not Null | 发起赎回的地址 |
| bank_account | String | Not Null | 银行账户 |
| amount | Numeric | Not Null | 赎回数量 |
| status | Enum | Not Null, Default 'requested' | 状态 (requested, submitted, confirmed, completed, failed) |
| tx_hash | String | Nullable | 销毁交易哈希 |
| admin_id | String | Nullable | 审批管理员ID |
| admin_address | String | Nullable | 审批管理员地址 |
| approved_at | DateTime | Nullable | 审批时间 |
| created_at | DateTime | Not Null, Default Now() | 创建时间 |

**索引**：
- 主键索引：id
- 用户索引：user_id
- 地址索引：from_address

### 4. withdraws 表（提现记录）

存储法币提现信息。

| 字段名 | 类型 | 约束 | 描述 |
|-------|------|------|------|
| id | Integer | Primary Key, Auto Increment | 记录唯一标识 |
| redeem_id | Integer | Foreign Key (redeems.id) | 关联的赎回记录 |
| user_id | String | Not Null | 用户标识 |
| amount | Numeric | Not Null | 提现金额 |
| bank_account | String | Not Null | 银行账户 |
| bank_name | String | Nullable | 银行名称 |
| beneficiary_name | String | Nullable | 收款人姓名 |
| status | Enum | Not Null, Default 'pending' | 状态 (pending, confirmed, completed, failed) |
| provider_info | JSON | Not Null, Default {} | 第三方支付提供商信息 |
| created_at | DateTime | Not Null, Default Now() | 创建时间 |

**索引**：
- 主键索引：id
- 外键索引：redeem_id
- 用户索引：user_id

### 5. transactions 表（交易日志）

存储系统操作日志。

| 字段名 | 类型 | 约束 | 描述 |
|-------|------|------|------|
| id | Integer | Primary Key, Auto Increment | 记录唯一标识 |
| tx_hash | String | Nullable | 交易哈希 |
| action | String | Not Null | 操作类型 |
| reference_id | Integer | Nullable | 关联记录ID |
| detail | JSON | Not Null, Default {} | 详细信息 |
| created_at | DateTime | Not Null, Default Now() | 创建时间 |

**索引**：
- 主键索引：id
- 交易哈希索引：tx_hash
- 操作类型索引：action

## 模型定义（Python 版本）

### 1. Deposit 模型

```python
class Deposit(Base):
    __tablename__ = "deposits"
    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False)
    fiat_amount = Column(Numeric, nullable=False)
    status = Column(Enum(DepositStatus), default=DepositStatus.pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    extra_info = Column(JSON, default={})
```

**状态枚举**：
```python
class DepositStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    minted = "minted"
    failed = "failed"
```

### 2. Mint 模型

```python
class Mint(Base):
    __tablename__ = "mints"
    id = Column(Integer, primary_key=True)
    deposit_id = Column(Integer, ForeignKey("deposits.id"), nullable=True)
    to_address = Column(String, nullable=False)
    amount = Column(Numeric, nullable=False)
    tx_hash = Column(String, nullable=True)
    status = Column(Enum(MintStatus), default=MintStatus.requested)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

**状态枚举**：
```python
class MintStatus(str, enum.Enum):
    requested = "requested"
    submitted = "submitted"
    confirmed = "confirmed"
    failed = "failed"
```

### 3. Redeem 模型

```python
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
```

**状态枚举**：
```python
class RedeemStatus(str, enum.Enum):
    requested = "requested"
    submitted = "submitted"
    confirmed = "confirmed"
    completed = "completed"
    failed = "failed"
```

### 4. Withdraw 模型

```python
class Withdraw(Base):
    __tablename__ = "withdraws"
    id = Column(Integer, primary_key=True)
    redeem_id = Column(Integer, ForeignKey("redeems.id"), nullable=False)
    user_id = Column(String, nullable=False)
    amount = Column(Numeric, nullable=False)
    bank_account = Column(String, nullable=False)
    bank_name = Column(String, nullable=True)
    beneficiary_name = Column(String, nullable=True)
    status = Column(Enum(WithdrawStatus), default=WithdrawStatus.pending)
    provider_info = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

**状态枚举**：
```python
class WithdrawStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    completed = "completed"
    failed = "failed"
```

### 5. TransactionLog 模型

```python
class TransactionLog(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    tx_hash = Column(String, nullable=True)
    action = Column(String)
    reference_id = Column(Integer, nullable=True)
    detail = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

## 模型定义（Go 版本）

Go 后端使用 GORM 定义相同的数据库模型，确保与 Python 版本的数据结构一致。

### 1. Deposit 模型

```go
type Deposit struct {
    ID        uint           `gorm:"primaryKey" json:"id"`
    UserID    string         `gorm:"not null" json:"user_id"`
    Amount    decimal.Decimal `gorm:"type:numeric;not null" json:"amount"`
    Status    string         `gorm:"default:pending" json:"status"`
    ExtraInfo datatypes.JSON  `gorm:"default:'{}'" json:"extra_info"`
    CreatedAt time.Time      `json:"created_at"`
}
```

### 2. Mint 模型

```go
type Mint struct {
    ID        uint           `gorm:"primaryKey" json:"id"`
    DepositID uint           `gorm:"not null" json:"deposit_id"`
    ToAddress string         `gorm:"not null" json:"to_address"`
    Amount    decimal.Decimal `gorm:"type:numeric;not null" json:"amount"`
    TxHash    string         `json:"tx_hash"`
    Status    string         `gorm:"default:requested" json:"status"`
    CreatedAt time.Time      `json:"created_at"`
}
```

### 3. Redeem 模型

```go
type Redeem struct {
    ID            uint           `gorm:"primaryKey" json:"id"`
    UserID        string         `gorm:"not null" json:"user_id"`
    FromAddress   string         `gorm:"not null" json:"from_address"`
    BankAccount   string         `gorm:"not null" json:"bank_account"`
    Amount        decimal.Decimal `gorm:"type:numeric;not null" json:"amount"`
    Status        string         `gorm:"default:requested" json:"status"`
    TxHash        string         `json:"tx_hash"`
    AdminID       string         `json:"admin_id"`
    AdminAddress  string         `json:"admin_address"`
    ApprovedAt    *time.Time     `json:"approved_at"`
    CreatedAt     time.Time      `json:"created_at"`
}
```

### 4. Withdraw 模型

```go
type Withdraw struct {
    ID              uint           `gorm:"primaryKey" json:"id"`
    RedeemID        uint           `gorm:"not null" json:"redeem_id"`
    UserID          string         `gorm:"not null" json:"user_id"`
    Amount          decimal.Decimal `gorm:"type:numeric;not null" json:"amount"`
    BankAccount     string         `gorm:"not null" json:"bank_account"`
    BankName        string         `json:"bank_name"`
    BeneficiaryName string         `json:"beneficiary_name"`
    Status          string         `gorm:"default:pending" json:"status"`
    ProviderInfo    datatypes.JSON  `gorm:"default:'{}'" json:"provider_info"`
    CreatedAt       time.Time      `json:"created_at"`
}
```

### 5. TransactionLog 模型

```go
type TransactionLog struct {
    ID          uint          `gorm:"primaryKey" json:"id"`
    TxHash      string        `json:"tx_hash"`
    Action      string        `gorm:"not null" json:"action"`
    ReferenceID uint          `json:"reference_id"`
    Detail      datatypes.JSON `gorm:"default:'{}'" json:"detail"`
    CreatedAt   time.Time     `json:"created_at"`
}
```

## 关系图

```
deposits (1) ←→ (1) mints
              ↓
           redeems (1) ←→ (1) withdraws

transactions (独立日志表)
```

## 状态流转

### 1. Deposit 状态流转

```
pending → confirmed → minted
     ↘          ↘
      → failed   → failed
```

### 2. Mint 状态流转

```
requested → submitted → confirmed
        ↘         ↘
         → failed   → failed
```

### 3. Redeem 状态流转

```
requested → submitted → confirmed → completed
        ↘         ↘         ↘
         → failed   → failed   → failed
```

### 4. Withdraw 状态流转

```
pending → confirmed → completed
      ↘         ↘
       → failed   → failed
```

## 数据验证

### 1. 金额验证

- 所有金额字段使用 `Numeric` 类型确保精度
- 前端和后端都进行金额有效性验证
- 防止负数和零值（除特殊业务场景外）

### 2. 地址验证

- Ethereum 地址使用校验和格式存储
- 前端和后端都进行地址格式验证
- 确保地址长度和字符有效性

### 3. 状态验证

- 使用枚举类型限制状态值范围
- 状态转换遵循预定义的业务规则
- 防止非法状态转换

## 性能优化

### 1. 索引策略

- 为常用查询字段创建索引
- 复合索引优化多条件查询
- 定期分析查询性能并调整索引

### 2. 分区策略

- 大表按时间分区提高查询效率
- 历史数据归档减少主表大小
- 实现冷热数据分离

### 3. 缓存策略

- 频繁访问的数据使用 Redis 缓存
- 缓存失效策略确保数据一致性
- 减少数据库查询压力

## 备份与恢复

### 1. 备份策略

- 每日全量备份
- 每小时增量备份
- 备份数据异地存储

### 2. 恢复策略

- 定期测试备份数据可恢复性
- 制定详细的灾难恢复计划
- 实现快速故障切换机制

## 安全考虑

### 1. 数据加密

- 敏感数据字段加密存储
- 数据传输使用 TLS 加密
- 数据库连接使用 SSL 加密

### 2. 访问控制

- 最小权限原则分配数据库访问权限
- 定期审查和更新访问权限
- 实现细粒度的数据访问控制

### 3. 审计日志

- 记录所有数据库操作
- 实现数据变更追踪
- 定期审计数据库安全日志

## 扩展性设计

### 1. 水平扩展

- 支持读写分离架构
- 实现数据库分片策略
- 支持多实例部署

### 2. 垂直扩展

- 支持字段扩展
- 支持表结构扩展
- 保持向后兼容性

### 3. 多币种支持

- 扩展模型支持多种稳定币
- 实现币种配置管理
- 支持汇率转换功能