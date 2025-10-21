# Go Backend (backend2)

这是使用 Go 语言重写的稳定币后端服务，完全兼容原 Python 后端的所有 API 接口。

## 技术栈

- **语言**: Go 1.21+
- **Web框架**: Gin
- **ORM**: GORM
- **数据库**: PostgreSQL
- **区块链**: go-ethereum (geth)

## 项目结构

```
backend2/
├── cmd/
│   └── server/
│       └── main.go           # 应用入口
├── internal/
│   ├── config/
│   │   └── config.go         # 配置管理
│   ├── database/
│   │   └── database.go       # 数据库初始化
│   ├── models/
│   │   └── models.go         # 数据模型
│   ├── blockchain/
│   │   └── client.go         # 区块链客户端
│   ├── handlers/
│   │   ├── deposit.go        # 存款接口
│   │   ├── redeem.go         # 赎回接口
│   │   ├── withdraw.go       # 提现接口
│   │   └── webhook.go        # Webhook接口
├── go.mod                    # Go模块依赖
├── Dockerfile                # Docker镜像
└── README.md                 # 本文件
```

## API 接口

所有接口与 Python 后端完全兼容：

### 存款相关
- `POST /deposit` - 创建存款记录
- `POST /mint/approve/:mint_id` - 批准铸币
- `GET /mints/:mint_id` - 查询铸币记录

### 赎回相关
- `POST /redeem` - 创建赎回申请
- `GET /redeems/:redeem_id` - 查询赎回记录
- `GET /redeems` - 列出赎回记录
- `POST /redeem/approve/:redeem_id` - 批准赎回并执行销毁

### 提现相关
- `POST /withdraw` - 创建提现申请
- `GET /withdraws/:withdraw_id` - 查询提现记录
- `POST /withdraw/confirm/:withdraw_id` - 确认提现

### Webhook
- `POST /webhook/bank_deposit` - 银行入金回调
- `POST /webhook/chain_tx` - 链上交易回调
- `POST /webhook/bank_transfer` - 银行转账回调

## 环境变量

与 Python 后端使用相同的环境变量：

```bash
DATABASE_URL=postgresql://postgres:postgres@db:5432/postgres?sslmode=disable
ETH_NODE_URL=http://node:8545
CHAIN_ID=31337
PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
TOKEN_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3
TOKEN_DECIMALS=6
ABI_PATH=/app/abi/USDCMock.abi.json
POLL_INTERVAL_SECONDS=3
```

## 本地开发

```bash
# 进入目录
cd backend2

# 下载依赖
go mod download

# 运行服务
go run cmd/server/main.go
```

## Docker 部署

已在 docker-compose.yml 中配置 backend2 服务，与原 backend 共享相同的数据库和区块链网络。

```bash
# 构建并启动 Go 后端
docker-compose up --build backend2
```

## 与 Python 后端的区别

1. **性能**: Go 编译型语言，性能更优
2. **并发**: 原生支持 goroutine，并发处理能力更强
3. **类型安全**: 静态类型，编译时检查错误
4. **部署**: 单一可执行文件，部署更简单

## 数据库迁移

Go 后端使用 GORM 的 AutoMigrate 功能，会自动创建表结构，与 Python 后端的 SQLAlchemy 模型完全兼容。
