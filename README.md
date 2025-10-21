# Stable-MVP - 稳定币发行演示系统

## 📖 项目简介

Stable-MVP 是一个**稳定币发行与赎回的全栈 Web3 演示系统**，展示了从传统法币支付到区块链稳定币铸造的完整业务闭环。

### 核心功能

本系统实现了稳定币生命周期的四大核心流程：

1. **法币入金（Deposit）**：用户发起法币存款请求，后端记录入金信息
2. **代币铸造（Mint）**：管理员审批后，调用智能合约铸造对应数量的 ERC-20 稳定币
3. **代币赎回（Redeem）**：用户发起赎回申请，链上销毁代币
4. **法币提现（Withdraw）**：确认销毁后，触发传统银行转账流程

### 技术架构

**前端**：React + Vite + Tailwind CSS + React Router  
**后端**：Python + FastAPI + SQLAlchemy + PostgreSQL 或 Go + Gin + GORM + PostgreSQL  
**区块链**：Solidity + Hardhat + OpenZeppelin + Web3.py  
**基础设施**：Docker + Docker Compose + Ganache（本地测试链）

---

## 🏗️ 项目结构

```
stable-mvp/
├── backend/                # FastAPI 后端服务（Python版本）
│   ├── app/
│   │   ├── routers/        # API 路由（redeem, withdraw, webhook）
│   │   ├── services/       # 业务逻辑层（deposit, redeem, transfer）
│   │   ├── blockchain_new/ # Web3 区块链交互封装
│   │   ├── models.py       # 数据库模型（Deposit, Mint, Redeem, Withdraw）
│   │   ├── schemas.py      # Pydantic 数据验证模型
│   │   ├── main.py         # FastAPI 应用入口
│   │   └── config.py       # 环境配置管理
│   ├── requirements.txt    # Python 依赖
│   └── Dockerfile          # 后端容器镜像
├── backend2/               # Gin 后端服务（Go版本，推荐使用）
│   ├── cmd/
│   │   └── server/
│   │       └── main.go     # 应用入口
│   ├── internal/
│   │   ├── config/         # 配置管理
│   │   ├── database/       # 数据库初始化
│   │   ├── models/         # 数据模型
│   │   ├── blockchain/     # 区块链客户端
│   │   └── handlers/       # API 处理器
│   ├── go.mod             # Go 模块依赖
│   ├── go.sum             # Go 模块校验和
│   └── Dockerfile         # 后端容器镜像
├── frontend/               # React 前端应用
│   ├── src/
│   │   ├── pages/          # 业务页面（Deposit, Mint, Redeem）
│   │   ├── components/     # 可复用组件（NavBar, FormInput, DataTable）
│   │   ├── api.js          # Axios API 封装
│   │   └── App.jsx         # 主应用组件
│   ├── package.json        # 前端依赖
│   └── vite.config.js      # Vite 构建配置
├── contracts/              # Solidity 智能合约
│   ├── contracts/
│   │   └── USDCMock.sol    # 模拟 USDC 的 ERC-20 合约
│   ├── scripts/
│   │   └── deploy.js       # 合约部署脚本
│   ├── abi/                # 合约 ABI 文件
│   └── hardhat.config.js   # Hardhat 配置
├── scripts/                # 辅助工具脚本
│   ├── sign_mint.js        # 铸币签名工具
│   └── generate_env_from_example.sh
├── docker-compose.yml      # 服务编排配置
└── .env                    # 环境变量配置
```

---

## 🚀 快速开始

### 前置要求

- **Docker** >= 20.10
- **Docker Compose** >= 1.29
- **Node.js** >= 16.x（用于合约部署）
- **npm** 或 **pnpm**

### 1. 启动基础服务

克隆项目并启动 Docker 容器：

```bash
# 克隆仓库
git clone <repository-url>
cd stable-mvp

# 启动 PostgreSQL 数据库 + Ganache 测试链 + 后端服务
docker-compose up --build -d
```

服务启动后：
- **后端 API**：http://localhost:8000
- **API 文档（Swagger）**：http://localhost:8000/docs
- **PostgreSQL**：localhost:5432
- **Ganache 测试链**：http://localhost:8545

> 💡 **提示**：项目包含两个后端实现：`backend`（Python + FastAPI）和 `backend2`（Go + Gin）。默认使用 `backend`，推荐使用 `backend2` 以获得更好的性能。

### 2. 部署智能合约

```bash
# 进入合约目录
cd contracts

# 安装依赖
npm install

# 部署到本地 Ganache 网络
npx hardhat run scripts/deploy.js --network localhost
```

**记录合约地址**：部署成功后，终端会显示类似以下信息：

```
Deploying contracts with: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
USDCMock deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
Granted MINTER_ROLE to deployer
```

### 3. 配置环境变量

将部署的合约地址更新到 `.env` 文件：

```bash
# .env 文件
TOKEN_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3  # 替换为实际部署地址
```

重启后端容器以应用配置：

```bash
docker-compose restart backend
```

> 💡 **提示**：如果使用 `backend2`（Go 后端），请确保在 `docker-compose.yml` 中正确配置环境变量。

### 4. 启动前端（可选）

如果需要使用 Web 界面：

```bash
cd frontend
npm install
npm run dev
```

访问：http://localhost:5173

---

## 🔄 业务流程演示

### 流程 1：法币入金 → 铸造代币

#### 1.1 用户发起存款

```bash
curl -X POST http://localhost:8000/deposit \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "fiat_amount": 100.00,
    "to_address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
  }'
```

**响应示例**：
```json
{
  "deposit_id": 1,
  "status": "pending"
}
```

#### 1.2 系统自动铸造代币

后端会自动：
1. 创建 Mint 记录
2. 调用智能合约 `mint()` 方法
3. 等待交易确认
4. 更新状态为 `confirmed`

查询铸造结果：

```bash
curl http://localhost:8000/mints/1
```

### 流程 2：赎回代币 → 法币提现

#### 2.1 用户发起赎回

```bash
curl -X POST http://localhost:8000/redeem \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "from_address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8",
    "bank_account": "6222021234567890",
    "amount": 50.00
  }'
```

#### 2.2 管理员审批并销毁代币

```bash
curl -X POST http://localhost:8000/redeem/approve/1 \
  -H "Content-Type: application/json" \
  -d '{
    "admin_id": "admin001",
    "admin_address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
  }'
```

系统会调用智能合约的 `burn()` 方法销毁代币。

#### 2.3 发起银行提现

```bash
curl -X POST http://localhost:8000/withdraw \
  -H "Content-Type: application/json" \
  -d '{
    "redeem_id": 1,
    "bank_account": "6222021234567890",
    "bank_name": "中国工商银行",
    "beneficiary_name": "张三",
    "amount": 50.00
  }'
```

#### 2.4 确认银行转账完成

```bash
curl -X POST http://localhost:8000/withdraw/confirm/1
```

---

## 📡 核心 API 端点

### 存款相关

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/deposit` | 创建法币存款记录并自动铸造代币 |
| GET  | `/deposits/{id}` | 查询存款记录 |

### 铸造相关

| 方法 | 端点 | 描述 |
|------|------|------|
| GET  | `/mints/{id}` | 查询铸造记录及交易哈希 |
| POST | `/mint/approve/{id}` | 管理员手动批准铸造 |

### 赎回相关

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/redeem` | 用户发起赎回申请 |
| GET  | `/redeems/{id}` | 查询赎回记录 |
| GET  | `/redeems` | 列出所有赎回记录 |
| POST | `/redeem/approve/{id}` | 管理员审批并执行链上销毁 |

### 提现相关

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/withdraw` | 创建提现申请 |
| GET  | `/withdraws/{id}` | 查询提现记录 |
| POST | `/withdraw/confirm/{id}` | 确认银行打款完成 |

### 其他

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/webhook/bank_transfer` | 银行回调通知接口 |
| GET  | `/docs` | Swagger API 文档 |

---

## 🔐 智能合约说明

### USDCMock.sol

基于 OpenZeppelin 标准库实现的 ERC-20 代币合约，模拟 USDC 功能。

**核心功能**：

- ✅ **铸造（Mint）**：仅 `MINTER_ROLE` 持有者可调用
- ✅ **销毁（Burn）**：仅 `MINTER_ROLE` 持有者可销毁指定地址的代币
- ✅ **暂停（Pause）**：紧急情况下冻结所有转账
- ✅ **角色管理**：基于 AccessControl 的权限控制

**关键方法**：

```solidity
function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE)
function burn(address from, uint256 amount) external onlyRole(MINTER_ROLE)
function pause() external onlyRole(PAUSER_ROLE)
```

**部署参数**：
- **Name**: USD Coin Mock
- **Symbol**: USDCM
- **Decimals**: 6（与真实 USDC 一致）

---

## 💾 数据库模型

### Deposit（存款记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| user_id | String | 用户标识 |
| fiat_amount | Numeric | 法币金额 |
| status | Enum | pending/confirmed/minted/failed |
| created_at | DateTime | 创建时间 |
| extra_info | JSON | 扩展信息（如目标地址） |

### Mint（铸造记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| deposit_id | Integer | 关联的存款记录 |
| to_address | String | 接收地址 |
| amount | Numeric | 铸造数量 |
| tx_hash | String | 交易哈希 |
| status | Enum | requested/submitted/confirmed/failed |

### Redeem（赎回记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| user_id | String | 用户标识 |
| from_address | String | 代币来源地址 |
| bank_account | String | 收款银行账号 |
| amount | Numeric | 赎回数量 |
| status | Enum | requested/submitted/confirmed/completed/failed |
| tx_hash | String | 销毁交易哈希 |
| admin_id | String | 审批管理员 |
| approved_at | DateTime | 审批时间 |

### Withdraw（提现记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| redeem_id | Integer | 关联的赎回记录 |
| user_id | String | 用户标识 |
| amount | Numeric | 提现金额 |
| bank_account | String | 银行账号 |
| bank_name | String | 银行名称 |
| beneficiary_name | String | 收款人姓名 |
| status | Enum | pending/confirmed/completed/failed |
| provider_info | JSON | 第三方支付提供商返回数据 |

---

## 🛠️ 开发调试

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 仅查看后端日志
docker-compose logs -f backend

# 查看数据库日志
docker-compose logs -f db
```

### 进入容器调试

```bash
# 进入后端容器
docker-compose exec backend bash

# 连接数据库
docker-compose exec db psql -U postgres -d postgres
```

### 重置环境

```bash
# 停止并删除所有容器和数据卷
docker-compose down -v

# 重新构建并启动
docker-compose up --build
```

> 💡 **提示**：如果要使用 `backend2`（Go 后端），请修改 `docker-compose.yml` 文件中的服务配置，将 `backend` 替换为 `backend2`。

### 前端开发模式

前端配置了 CORS 允许本地开发，支持热重载：

```bash
cd frontend
npm run dev
```

修改代码后浏览器会自动刷新。

---

## 📝 配置说明

### 环境变量（.env）

```bash
# 数据库配置
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/postgres

# 区块链节点（本地 Ganache）
ETH_NODE_URL=http://host.docker.internal:8545
CHAIN_ID=31337

# 部署者私钥（测试环境用，切勿用于生产）
PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80

# 合约地址（部署后填写）
TOKEN_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3

# 代币精度
TOKEN_DECIMALS=6
```

⚠️ **安全警告**：
- `PRIVATE_KEY` 示例为 Hardhat 默认测试私钥，**生产环境必须替换**
- 生产部署需使用 HSM/MPC 管理私钥
- 切勿将真实私钥提交到代码仓库

---

## 🧪 测试

### 单元测试（待完善）

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm test

# 合约测试
cd contracts
npx hardhat test
```

### 集成测试

使用 Postman 或 cURL 按业务流程测试：

1. ✅ 创建存款 → 验证铸造
2. ✅ 发起赎回 → 验证销毁
3. ✅ 申请提现 → 验证状态流转

---

## ⚠️ 重要声明

### 当前限制

本项目为 **MVP 演示版本**，不适合直接用于生产环境。以下功能仅为模拟实现：

- ❌ **私钥管理**：使用硬编码测试私钥，生产需使用 HSM/MPC/KMS
- ❌ **银行对接**：提现流程为模拟，生产需对接真实银行 API
- ❌ **KYC/AML**：未实现用户身份验证和反洗钱审查
- ❌ **多重签名**：铸造/销毁由单一管理员执行，生产需多重审批
- ❌ **审计日志**：缺少完整的合规审计追踪
- ❌ **高可用**：单点服务，生产需负载均衡和容灾

### 后端选择

项目提供了两个后端实现：
- `backend`：基于 Python + FastAPI 的实现
- `backend2`：基于 Go + Gin 的实现（推荐）

推荐使用 `backend2`（Go 版本）因为它具有更好的性能和更低的资源消耗。两个版本提供相同的功能和 API 接口，可以根据团队技术栈偏好选择使用。

有关后端选择的详细信息，请参阅 [后端选择指南](BACKEND_SELECTION_GUIDE.md)。

### 生产环境需补充

1. **安全加固**：
   - 使用 AWS KMS / Google Cloud KMS 管理私钥
   - 实现多重签名方案（如 Gnosis Safe）
   - 添加速率限制和防 DDoS 措施

2. **合规流程**：
   - 集成 KYC 服务商（如 Jumio, Onfido）
   - 实现交易监控和可疑活动报告
   - 遵循当地监管要求（如美国 FinCEN）

3. **银行集成**：
   - 对接真实银行 API（如 Plaid, Stripe Treasury）
   - 实现资金托管账户管理
   - 添加对账和结算流程

4. **运维监控**：
   - 集成日志聚合（如 ELK Stack）
   - 添加性能监控（如 Prometheus + Grafana）
   - 设置告警机制（如 PagerDuty）

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 分支策略

- `main`：稳定版本
- `develop`：开发分支
- `feature/*`：新功能开发
- `fix/*`：问题修复

### 提交规范

```
feat: 添加用户身份验证功能
fix: 修复铸造时精度丢失问题
docs: 更新 API 文档
refactor: 重构区块链交互层
```

---

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

## 📞 联系方式

- **问题反馈**：提交 GitHub Issue
- **技术讨论**：开启 Discussion

---

## 🙏 致谢

本项目使用了以下开源技术：

- [FastAPI](https://fastapi.tiangolo.com/) - 现代 Python Web 框架
- [Gin](https://gin-gonic.com/) - Go Web 框架
- [React](https://react.dev/) - 前端 UI 库
- [OpenZeppelin](https://openzeppelin.com/) - Solidity 安全合约库
- [Hardhat](https://hardhat.org/) - 以太坊开发环境
- [Ganache](https://trufflesuite.com/ganache/) - 本地区块链测试网络

---

**最后更新时间**：2025-10-21