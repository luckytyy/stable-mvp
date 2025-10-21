# 系统架构与工作流程文档

## 系统架构概览

Stable-MVP 采用现代化的微服务架构设计，将前端、后端、数据库和区块链组件分离，确保系统的可扩展性、可维护性和安全性。

### 架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                            用户浏览器                              │
└─────────────────────┬─────────────────────────────────────────────┘
                      │ HTTP/HTTPS
┌─────────────────────▼─────────────────────────────────────────────┐
│                        前端应用 (React)                          │
└─────────────────────┬─────────────────────────────────────────────┘
                      │ RESTful API
┌─────────────────────▼─────────────────────────────────────────────┐
│                   后端服务 (FastAPI 或 Gin)                     │
├───────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────┐ │
│  │ API 路由层   │  │ 业务逻辑层   │  │ 区块链交互层            │ │
│  └──────────────┘  └──────────────┘  └─────────────────────────┘ │
└─────────────────────┬─────────────────────────────────────────────┘
                      │ 数据库操作 / 区块链调用
┌─────────────────────▼─────────────────────────────────────────────┐
│  PostgreSQL 数据库         以太坊区块链 (Ganache/主网)           │
└───────────────────────────────────────────────────────────────────┘
```

### 技术栈

**前端**：
- React 18：现代前端框架
- Vite：快速构建工具
- Tailwind CSS：实用优先的 CSS 框架
- Axios：HTTP 客户端

**后端**：
- Python 3.10+ 或 Go 1.19+：编程语言
- FastAPI 或 Gin：高性能 Web 框架
- SQLAlchemy 或 GORM：ORM 框架
- PostgreSQL：关系型数据库
- Web3.py 或 go-ethereum：以太坊交互库

**区块链**：
- Solidity 0.8+：智能合约语言
- Hardhat：开发环境
- OpenZeppelin：安全合约库
- Ganache：本地测试网络

**基础设施**：
- Docker：容器化部署
- Docker Compose：服务编排
- Nginx：反向代理（生产环境）

## 核心组件详解

### 1. 前端应用

#### 技术特点
- 基于 React Hooks 的函数式组件
- 使用 Context API 进行状态管理
- 响应式设计适配不同设备
- 组件化开发提高代码复用性

#### 主要页面
1. **存款页面 (DepositPage)**：用户发起法币存款
2. **铸造页面 (MintPage)**：管理员查看和批准铸造请求
3. **赎回页面 (RedeemPage)**：用户发起代币赎回
4. **审批页面 (ApprovePage)**：管理员审批赎回请求
5. **交易记录页面 (TransactionsPage)**：查看所有交易记录

#### API 封装
```javascript
// src/api.js
const API_BASE = "http://localhost:8000";

export const api = {
  deposit: (data) => axios.post(`${API_BASE}/deposit`, data),
  mint: (data) => axios.post(`${API_BASE}/mint`, data),
  redeem: (data) => axios.post(`${API_BASE}/redeem`, data),
  approve: (data) => axios.post(`${API_BASE}/redeem/approve`, data),
  listTransactions: () => axios.get(`${API_BASE}/transactions`),
  getRedeem: (id) => axios.get(`${API_BASE}/redeems/${id}`),
};
```

### 2. 后端服务

#### 服务架构
后端采用分层架构设计：
1. **API 路由层**：处理 HTTP 请求和响应
2. **业务逻辑层**：实现核心业务逻辑
3. **数据访问层**：与数据库交互
4. **区块链交互层**：与智能合约交互

#### 核心模块（Python 版本）

**API 路由模块**：
- `deposit_router.py`：处理存款相关请求
- `mint_router.py`：处理铸造相关请求
- `redeem_router.py`：处理赎回相关请求
- `withdraw_router.py`：处理提现相关请求
- `webhook_router.py`：处理外部回调

**业务逻辑模块**：
- `deposit_service.py`：存款业务逻辑
- `redeem_service.py`：赎回业务逻辑
- `withdraw_service.py`：提现业务逻辑

**区块链交互模块**：
- `blockchain.py`：封装 Web3.py 操作

#### 异步处理（Python 版本）
使用 FastAPI 的异步特性提高并发处理能力：
```python
@router.post("/deposit")
async def create_deposit(payload: DepositCreate):
    async with AsyncSessionLocal() as session:
        # 异步数据库操作
```

#### 核心模块（Go 版本）

**API 路由模块**：
- `handlers/deposit.go`：处理存款相关请求
- `handlers/redeem.go`：处理赎回相关请求
- `handlers/withdraw.go`：处理提现相关请求
- `handlers/webhook.go`：处理外部回调

**业务逻辑模块**：
- `models/models.go`：数据模型和业务逻辑

**区块链交互模块**：
- `blockchain/client.go`：封装 go-ethereum 操作

#### 并发处理（Go 版本）
使用 Go 的 goroutine 特性提高并发处理能力：
```go
func createDeposit(c *gin.Context) {
    // 并发数据库操作
    go processDeposit(payload)
}```

### 3. 数据库层

#### 连接池管理（Python 版本）
使用 SQLAlchemy 的异步连接池：
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_async_engine(settings.DATABASE_URL, echo=True, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
```

#### 连接池管理（Go 版本）
使用 GORM 的连接池：
```go
db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
sqlDB, _ := db.DB()
sqlDB.SetMaxIdleConns(10)
sqlDB.SetMaxOpenConns(100)
```

#### 事务管理（Python 版本）
采用显式事务管理确保数据一致性：
```python
async with AsyncSessionLocal() as session:
    # 数据库操作
    await session.commit()
```

#### 事务管理（Go 版本）
使用 GORM 的事务管理：
```go
tx := db.Begin()
// 数据库操作
tx.Commit()
```

### 4. 区块链层

#### 智能合约交互（Python 版本）
通过 Web3.py 与智能合约交互：
```python
class Blockchain:
    def mint(self, to_address: str, amount):
        # 构建交易
        tx = self.token.functions.mint(to, amount_units).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 300000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "chainId": self.chain_id
        })
        # 签名并发送
        signed = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        return self.w3.to_hex(tx_hash)
```

#### 智能合约交互（Go 版本）
通过 go-ethereum 与智能合约交互：
```go
func (bc *Blockchain) Mint(toAddress string, amount *big.Int) (string, error) {
    // 构建交易
    tx, err := bc.token.Mint(bc.auth, common.HexToAddress(toAddress), amount)
    if err != nil {
        return "", err
    }
    // 发送交易
    return tx.Hash().Hex(), nil
}
```

#### 事件监听（Python 版本）
轮询机制监听链上交易状态：
```python
def get_receipt(self, tx_hash: str, timeout: int = 120):
    return self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
```

#### 事件监听（Go 版本）
轮询机制监听链上交易状态：
```go
func (bc *Blockchain) GetReceipt(txHash string) (*types.Receipt, error) {
    hash := common.HexToHash(txHash)
    return bc.client.TransactionReceipt(context.Background(), hash)
}```

## 核心业务流程

### 1. 法币入金 → 铸造代币流程

#### 流程图
```
用户发起存款 → 创建 Deposit 记录 → 银行确认 → 创建 Mint 记录 → 
调用合约铸造 → 监听交易确认 → 更新状态为 confirmed
```

#### 详细步骤

1. **用户发起存款**
   - 前端调用 `/deposit` 接口
   - 后端创建 Deposit 记录，状态为 `pending`

2. **银行确认**
   - 通过 `/webhook/bank_deposit` 回调确认
   - 更新 Deposit 状态为 `confirmed`
   - 自动创建 Mint 记录，状态为 `requested`

3. **代币铸造**
   - 后端调用智能合约 `mint()` 方法
   - 更新 Mint 状态为 `submitted`
   - 记录交易哈希

4. **交易确认**
   - 监听链上交易确认
   - 通过 `/webhook/chain_tx` 回调更新状态
   - 更新 Mint 状态为 `confirmed`
   - 更新 Deposit 状态为 `minted`

### 2. 代币赎回 → 法币提现流程

#### 流程图
```
用户发起赎回 → 创建 Redeem 记录 → 管理员审批 → 调用合约销毁 → 
监听交易确认 → 创建 Withdraw 记录 → 银行转账 → 确认完成
```

#### 详细步骤

1. **用户发起赎回**
   - 前端调用 `/redeem` 接口
   - 后端创建 Redeem 记录，状态为 `requested`

2. **管理员审批**
   - 管理员调用 `/redeem/approve/{id}` 接口
   - 后端调用智能合约 `burn()` 方法
   - 更新 Redeem 状态为 `submitted`
   - 记录交易哈希和审批信息

3. **交易确认**
   - 监听链上交易确认
   - 通过 `/webhook/chain_tx` 回调更新状态
   - 更新 Redeem 状态为 `confirmed`

4. **创建提现记录**
   - 自动创建 Withdraw 记录，状态为 `pending`

5. **银行转账**
   - 模拟银行转账流程
   - 通过 `/webhook/bank_transfer` 回调更新状态
   - 更新 Withdraw 状态为 `completed`

## 系统监控与日志

### 日志架构

#### 应用日志
- 使用 Python 标准日志模块
- 按级别分类（DEBUG, INFO, WARNING, ERROR, CRITICAL）
- 结构化日志格式便于分析

#### 交易日志
- `TransactionLog` 表记录所有关键操作
- 包含交易哈希、操作类型、关联ID和详细信息
- 用于审计和问题排查

### 监控指标

#### API 性能监控
- 请求响应时间
- 错误率统计
- 并发请求数

#### 区块链监控
- 交易成功率
- Gas 费用统计
- 网络连接状态

#### 数据库监控
- 连接池使用情况
- 查询性能统计
- 错误率监控

## 安全架构

### 认证与授权

#### API 安全
- 当前版本未实现认证（MVP 阶段）
- 生产环境需实现 JWT 或 OAuth2 认证
- 基于角色的访问控制（RBAC）

#### 区块链安全
- 私钥安全管理
- 多重签名机制
- 交易签名验证

### 数据安全

#### 传输安全
- HTTPS 加密传输
- 数据库连接 SSL 加密
- API 密钥保护

#### 存储安全
- 敏感数据加密存储
- 数据库访问控制
- 定期安全审计

## 部署架构

### 开发环境

使用 Docker Compose 编排以下服务：
1. **PostgreSQL**：数据存储
2. **Ganache**：本地以太坊测试网络
3. **Backend**：后端服务（可选择 FastAPI Python 版本或 Gin Go 版本）
4. **Frontend**：React 开发服务器

> 💡 **提示**：项目提供了两个后端实现，推荐使用 `backend2`（Go + Gin）以获得更好的性能。

### 生产环境

#### 容器编排
- 使用 Kubernetes 或 ECS 进行容器编排
- 实现服务自动扩缩容
- 配置健康检查和故障恢复

#### 负载均衡
- 使用 Nginx 或云服务商负载均衡器
- 实现 SSL 终止
- 配置请求路由和限流

#### 数据库高可用
- 主从复制提高读取性能
- 自动故障切换确保服务连续性
- 定期备份和灾难恢复

#### 区块链连接
- 使用 Infura 或 Alchemy 等专业服务
- 实现多节点连接提高可用性
- 配置重试机制处理网络波动

## 性能优化

### 前端优化

#### 打包优化
- 使用 Vite 进行代码分割
- 实现懒加载减少初始包大小
- 压缩静态资源

#### 运行时优化
- 使用 React.memo 优化组件渲染
- 实现虚拟滚动处理大量数据
- 缓存 API 响应减少重复请求

### 后端优化

#### 数据库优化
- 合理使用索引提高查询性能
- 实现连接池复用减少连接开销
- 使用批量操作提高数据处理效率

#### API 优化
- 实现请求缓存减少重复计算
- 使用异步处理提高并发能力
- 实现分页处理大量数据查询

#### 区块链优化
- 批量处理交易减少网络开销
- 合理设置 Gas 价格平衡成本和速度
- 实现交易池管理避免重复交易

## 扩展性设计

### 水平扩展

#### 微服务拆分
- 将不同业务模块拆分为独立服务
- 实现服务间异步通信
- 使用消息队列解耦服务依赖

#### 数据库分片
- 按用户ID或时间进行数据分片
- 实现读写分离提高性能
- 使用分布式数据库方案

### 垂直扩展

#### 功能模块化
- 插件化设计支持功能扩展
- 配置化管理业务规则
- 实现多租户支持

#### 多链支持
- 抽象区块链交互层
- 支持多种区块链网络
- 实现跨链操作能力

## 故障处理与恢复

### 常见故障场景

#### 数据库连接失败
- 实现连接重试机制
- 配置连接超时和失败处理
- 使用断路器模式防止雪崩

#### 区块链网络不稳定
- 实现多节点连接
- 配置重试策略和超时机制
- 缓存关键数据减少依赖

#### API 服务异常
- 实现健康检查接口
- 配置自动重启机制
- 使用负载均衡器故障转移

### 灾难恢复

#### 数据备份
- 定期全量备份
- 实时增量备份
- 异地备份存储

#### 服务恢复
- 制定详细的恢复流程
- 定期演练恢复过程
- 实现快速故障切换

## 后端选择

项目提供了两个后端实现：
- `backend`：基于 Python + FastAPI 的实现
- `backend2`：基于 Go + Gin 的实现（推荐）

推荐使用 `backend2`（Go 版本）因为它具有更好的性能和更低的资源消耗。两个版本提供相同的功能和 API 接口，可以根据团队技术栈偏好选择使用。

## 合规与审计

### 数据保护

#### 用户隐私
- 符合 GDPR 等数据保护法规
- 实现数据最小化收集
- 提供用户数据访问和删除功能

#### 交易审计
- 完整记录所有交易流程
- 实现不可篡改的日志存储
- 支持合规报告生成

### 监管要求

#### KYC/AML
- 集成第三方 KYC 服务商
- 实现交易监控和可疑活动报告
- 遵循当地金融监管要求

#### 财务审计
- 实现资金流水完整追踪
- 支持第三方审计访问
- 定期生成财务报表