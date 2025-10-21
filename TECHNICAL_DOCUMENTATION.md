# Stable-MVP 技术文档

## 系统架构概述

Stable-MVP 是一个稳定币发行与赎回系统，采用微服务架构设计，包含以下核心组件：

1. **前端应用**：基于 React 的用户界面
2. **后端服务**：基于 FastAPI 的 RESTful API 服务或基于 Gin 的 Go API 服务
3. **数据库层**：PostgreSQL 关系型数据库
4. **区块链层**：以太坊智能合约（ERC-20 代币）
5. **消息队列**：用于异步任务处理（可选）

## 系统工作流程

### 1. 法币入金流程（Deposit Flow）

1. 用户通过前端或 API 发起存款请求
2. 后端创建 Deposit 记录，状态为 pending
3. 模拟银行确认存款（通过 webhook）
4. 系统自动创建 Mint 记录并调用智能合约铸造代币
5. 监听链上交易确认铸造完成

### 2. 代币赎回流程（Redeem Flow）

1. 用户发起赎回请求，指定赎回数量和银行账户
2. 系统创建 Redeem 记录，状态为 requested
3. 管理员审批赎回请求
4. 系统调用智能合约销毁代币
5. 监听链上交易确认销毁完成

### 3. 法币提现流程（Withdraw Flow）

1. 系统确认代币销毁后，创建 Withdraw 记录
2. 触发银行转账流程（模拟）
3. 银行回调确认转账完成
4. 更新 Withdraw 记录状态为 completed

## API 接口规范

### 1. 存款相关接口

#### 创建存款记录
```
POST /deposit
```

**请求参数：**
```json
{
  "user_id": "string",
  "fiat_amount": "number",
  "to_address": "string"
}
```

**响应：**
```json
{
  "deposit_id": "integer",
  "status": "string"
}
```

#### 查询存款记录
```
GET /deposits/{id}
```

**响应：**
```json
{
  "id": "integer",
  "user_id": "string",
  "fiat_amount": "string",
  "status": "string",
  "created_at": "datetime",
  "extra_info": "object"
}
```

### 2. 铸造相关接口

#### 查询铸造记录
```
GET /mints/{id}
```

**响应：**
```json
{
  "id": "integer",
  "deposit_id": "integer",
  "to_address": "string",
  "amount": "string",
  "status": "string",
  "tx_hash": "string"
}
```

#### 管理员批准铸造
```
POST /mint/approve/{id}
```

**请求参数：**
```json
{
  "admin_address": "string",
  "timestamp": "integer",
  "signature": "string"
}
```

**响应：**
```json
{
  "mint_id": "integer",
  "status": "string",
  "tx_hash": "string"
}
```

### 3. 赎回相关接口

#### 创建赎回请求
```
POST /redeem
```

**请求参数：**
```json
{
  "user_id": "string",
  "from_address": "string",
  "bank_account": "string",
  "amount": "number"
}
```

**响应：**
```json
{
  "id": "integer",
  "user_id": "string",
  "from_address": "string",
  "bank_account": "string",
  "amount": "string",
  "status": "string",
  "created_at": "datetime"
}
```

#### 查询赎回记录
```
GET /redeems/{id}
```

**响应：**
```json
{
  "id": "integer",
  "user_id": "string",
  "from_address": "string",
  "bank_account": "string",
  "amount": "string",
  "status": "string",
  "tx_hash": "string",
  "admin_id": "string",
  "admin_address": "string",
  "approved_at": "datetime",
  "created_at": "datetime"
}
```

#### 管理员审批赎回
```
POST /redeem/approve/{id}
```

**请求参数：**
```json
{
  "admin_id": "string",
  "admin_address": "string"
}
```

**响应：**
```json
{
  "id": "integer",
  "user_id": "string",
  "from_address": "string",
  "bank_account": "string",
  "amount": "string",
  "status": "string",
  "tx_hash": "string",
  "admin_id": "string",
  "admin_address": "string",
  "approved_at": "datetime",
  "created_at": "datetime"
}
```

### 4. 提现相关接口

#### 创建提现请求
```
POST /withdraw
```

**请求参数：**
```json
{
  "redeem_id": "integer",
  "bank_account": "string",
  "bank_name": "string",
  "beneficiary_name": "string",
  "amount": "number"
}
```

**响应：**
```json
{
  "id": "integer",
  "status": "string",
  "amount": "string",
  "bank_account": "string",
  "bank_name": "string",
  "beneficiary_name": "string",
  "created_at": "datetime"
}
```

#### 查询提现记录
```
GET /withdraws/{id}
```

**响应：**
```json
{
  "id": "integer",
  "status": "string",
  "amount": "string",
  "bank_account": "string",
  "bank_name": "string",
  "beneficiary_name": "string",
  "created_at": "datetime"
}
```

#### 确认提现完成
```
POST /withdraw/confirm/{id}
```

**响应：**
```json
{
  "withdraw_id": "integer",
  "status": "string"
}
```

### 5. Webhook 接口

#### 银行存款确认回调
```
POST /webhook/bank_deposit
```

**请求参数：**
```json
{
  "user_id": "string",
  "amount": "number",
  "to_address": "string",
  "deposit_id": "integer"
}
```

**响应：**
```json
{
  "deposit_id": "integer",
  "mint_id": "integer",
  "mint_status": "string"
}
```

#### 链上交易结果回调
```
POST /webhook/chain_tx
```

**请求参数：**
```json
{
  "tx_hash": "string",
  "status": "integer",
  "mint_id": "integer",
  "redeem_id": "integer"
}
```

**响应：**
```json
{
  "ok": "boolean",
  "type": "string",
  "status": "string"
}
```

#### 银行转账回调
```
POST /webhook/bank_transfer
```

**请求参数：**
```json
{
  "withdraw_id": "integer",
  "status": "string",
  "provider_info": "object"
}
```

**响应：**
```json
{
  "withdraw_id": "integer",
  "status": "string"
}
```

## 数据模型

### Deposit（存款记录）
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

### Mint（铸造记录）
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

### Redeem（赎回记录）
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

### Withdraw（提现记录）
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

### TransactionLog（交易日志）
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

## 智能合约接口

### USDCMock 合约

基于 OpenZeppelin 的 ERC-20 实现，扩展了铸造和销毁功能。

#### 核心方法

1. **mint(address to, uint256 amount)**
   - 功能：铸造指定数量的代币到目标地址
   - 权限：仅 MINTER_ROLE 可调用
   - 参数：
     - `to`：接收代币的地址
     - `amount`：铸造数量（最小单位）

2. **burn(address from, uint256 amount)**
   - 功能：销毁指定地址的代币
   - 权限：仅 MINTER_ROLE 可调用
   - 参数：
     - `from`：被销毁代币的地址
     - `amount`：销毁数量（最小单位）

3. **pause()**
   - 功能：暂停所有代币转账
   - 权限：仅 PAUSER_ROLE 可调用

4. **unpause()**
   - 功能：恢复代币转账
   - 权限：仅 PAUSER_ROLE 可调用

#### 事件

1. **Transfer(address indexed from, address indexed to, uint256 value)**
   - 代币转账事件

2. **Approval(address indexed owner, address indexed spender, uint256 value)**
   - 授权事件

3. **Paused(address account)**
   - 暂停事件

4. **Unpaused(address account)**
   - 恢复事件

## 区块链交互层

### Blockchain 客户端

封装了与以太坊智能合约的交互逻辑。

#### 核心方法

1. **mint(to_address: str, amount: Decimal)**
   - 功能：调用合约的 mint 方法
   - 参数：
     - `to_address`：接收代币的地址
     - `amount`：铸造数量（标准单位）
   - 返回：交易哈希

2. **burn(from_address: str, amount: Decimal)**
   - 功能：调用合约的 burn 方法
   - 参数：
     - `from_address`：被销毁代币的地址
     - `amount`：销毁数量（标准单位）
   - 返回：交易哈希

3. **get_receipt(tx_hash: str, timeout: int = 120)**
   - 功能：获取交易回执
   - 参数：
     - `tx_hash`：交易哈希
     - `timeout`：超时时间（秒）
   - 返回：交易回执对象

## 配置管理

系统通过环境变量进行配置管理：

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| DATABASE_URL | postgresql+asyncpg://postgres:postgres@db:5432/postgres | 数据库连接字符串 |
| ETH_NODE_URL | http://node:8545 | 以太坊节点 URL |
| CHAIN_ID | 31337 | 链 ID |
| PRIVATE_KEY | "" | 管理员私钥 |
| TOKEN_ADDRESS | "" | 代币合约地址 |
| TOKEN_DECIMALS | 6 | 代币精度 |
| ABI_PATH | /app/abi/USDCMock.abi.json | 合约 ABI 路径 |

## 安全考虑

1. **私钥管理**：生产环境应使用硬件安全模块（HSM）或密钥管理服务（KMS）
2. **API 认证**：当前版本未实现认证，生产环境需添加 JWT 或 OAuth2
3. **输入验证**：所有 API 输入都应进行严格验证
4. **速率限制**：防止 API 滥用
5. **审计日志**：记录所有关键操作用于合规审计

## 部署架构

### 开发环境

使用 Docker Compose 编排以下服务：
- PostgreSQL 数据库
- Ganache 本地测试链
- 后端服务（可选择 FastAPI Python 版本或 Gin Go 版本）
- React 前端应用（可选）

> 💡 **提示**：项目提供了两个后端实现，推荐使用 `backend2`（Go + Gin）以获得更好的性能。

### 生产环境建议

1. **数据库**：使用云数据库服务（如 AWS RDS, Google Cloud SQL）
2. **区块链**：连接到主网或测试网节点（如 Infura, Alchemy）
3. **后端服务**：使用 Kubernetes 或 ECS 进行容器编排
4. **前端应用**：部署到 CDN（如 AWS S3 + CloudFront）
5. **监控告警**：集成 Prometheus + Grafana + AlertManager
6. **日志管理**：使用 ELK Stack 或类似解决方案

## 扩展性考虑

1. **多代币支持**：通过配置支持多种稳定币
2. **多链支持**：扩展区块链交互层以支持其他链
3. **KYC/AML 集成**：集成第三方 KYC 服务
4. **银行网关**：对接真实银行 API
5. **多重签名**：实现基于 Gnosis Safe 的多重签名方案
6. **国际化**：支持多语言界面

## 后端选择

项目提供了两个后端实现：
- `backend`：基于 Python + FastAPI 的实现
- `backend2`：基于 Go + Gin 的实现（推荐）

推荐使用 `backend2`（Go 版本）因为它具有更好的性能和更低的资源消耗。两个版本提供相同的功能和 API 接口，可以根据团队技术栈偏好选择使用。