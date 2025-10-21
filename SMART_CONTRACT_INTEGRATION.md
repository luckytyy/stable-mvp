# 智能合约功能与集成文档

## 概述

Stable-MVP 系统使用基于 OpenZeppelin 标准的 ERC-20 智能合约来实现稳定币的铸造和销毁功能。合约名为 `USDCMock`，模拟真实的 USDC 稳定币功能，但增加了管理员控制的铸造和销毁能力。

## 合约功能详解

### 1. 合约结构

`USDCMock.sol` 合约继承自三个 OpenZeppelin 合约：
1. `ERC20`：标准 ERC-20 代币功能
2. `AccessControl`：基于角色的访问控制
3. `Pausable`：合约暂停功能

### 2. 角色定义

合约定义了两个核心角色：
- `MINTER_ROLE`：拥有铸造和销毁代币的权限
- `PAUSER_ROLE`：拥有暂停和恢复合约的权限

### 3. 核心功能

#### 3.1 代币铸造 (Mint)

```solidity
function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE)
```

**功能描述**：
- 仅拥有 `MINTER_ROLE` 角色的地址可以调用
- 向指定地址 `to` 铸造 `amount` 数量的代币
- 铸造的代币会增加到目标地址的余额和总供应量

**参数说明**：
- `to`：接收代币的地址
- `amount`：铸造数量（最小单位，如 wei）

**权限控制**：
- 使用 `onlyRole(MINTER_ROLE)` 修饰符确保只有授权地址可以调用

#### 3.2 代币销毁 (Burn)

```solidity
function burn(address from, uint256 amount) external onlyRole(MINTER_ROLE)
```

**功能描述**：
- 仅拥有 `MINTER_ROLE` 角色的地址可以调用
- 从指定地址 `from` 销毁 `amount` 数量的代币
- 销毁的代币会从目标地址的余额和总供应量中扣除

**参数说明**：
- `from`：被销毁代币的地址
- `amount`：销毁数量（最小单位，如 wei）

**权限控制**：
- 使用 `onlyRole(MINTER_ROLE)` 修饰符确保只有授权地址可以调用

#### 3.3 合约暂停

```solidity
function pause() external onlyRole(PAUSER_ROLE)
function unpause() external onlyRole(PAUSER_ROLE)
```

**功能描述**：
- `pause()`：暂停所有代币转账功能
- `unpause()`：恢复代币转账功能
- 仅拥有 `PAUSER_ROLE` 角色的地址可以调用

**使用场景**：
- 紧急情况下冻结所有转账
- 合约升级维护期间暂停服务

#### 3.4 转账前检查

```solidity
function _beforeTokenTransfer(address from, address to, uint256 amount) internal override
```

**功能描述**：
- 在每次代币转账前执行检查
- 如果合约处于暂停状态，则阻止转账

## 合约部署与初始化

### 1. 部署参数

合约构造函数接受两个参数：
- `name`：代币名称（如 "USD Coin Mock"）
- `symbol`：代币符号（如 "USDCM"）

### 2. 角色初始化

在构造函数中，部署者地址自动获得以下角色：
- `DEFAULT_ADMIN_ROLE`：可以管理其他角色的管理员角色
- 通过继承的 `AccessControl` 功能可以授予其他地址相应角色

### 3. 部署脚本

部署脚本位于 `contracts/scripts/deploy.js`：

```javascript
async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with:", deployer.address);

  const USDCMock = await ethers.getContractFactory("USDCMock");
  const token = await USDCMock.deploy("USD Coin Mock", "USDCM");
  await token.waitForDeployment();

  const tokenAddress = await token.getAddress();
  console.log("USDCMock deployed to:", tokenAddress);

  // 授予部署者 MINTER_ROLE
  const MINTER_ROLE = await token.MINTER_ROLE();
  await token.grantRole(MINTER_ROLE, deployer.address);
  console.log("Granted MINTER_ROLE to deployer");
}
```

## 后端集成

### 1. 区块链客户端（Python 版本）

后端通过 `backend/app/blockchain.py` 文件中的 `Blockchain` 类与智能合约交互：

#### 1.1 初始化

```python
class Blockchain:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.ETH_NODE_URL))
        self.chain_id = int(settings.CHAIN_ID)
        # 加载合约 ABI 和地址
        # 初始化管理员账户
```

#### 1.2 铸造功能

```python
def mint(self, to_address: str, amount):
    # 转换地址为校验和格式
    # 将金额转换为最小单位
    # 构建交易
    # 签名并发送交易
    # 返回交易哈希
```

#### 1.3 销毁功能

```python
def burn(self, from_address: str, amount):
    # 转换地址为校验和格式
    # 将金额转换为最小单位
    # 构建交易
    # 签名并发送交易
    # 返回交易哈希
```

### 2. 交易监控（Python 版本）

后端服务通过轮询方式监控链上交易状态：

```python
def get_receipt(self, tx_hash: str, timeout: int = 120):
    return self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
```

### 3. 金额转换（Python 版本）

系统使用 6 位小数精度（与 USDC 一致）：

```python
def to_units(self, amount: Decimal) -> int:
    factor = 10 ** int(settings.TOKEN_DECIMALS)
    return int(Decimal(amount) * factor)
```

### 4. 区块链客户端（Go 版本）

Go 后端通过 `backend2/internal/blockchain/client.go` 文件中的 `Blockchain` 结构体与智能合约交互：

#### 4.1 初始化

```go
func NewBlockchain(config *Config) (*Blockchain, error) {
    // 初始化以太坊客户端
    // 加载合约 ABI 和地址
    // 初始化管理员账户
}
```

#### 4.2 铸造功能

```go
func (bc *Blockchain) Mint(toAddress string, amount *big.Int) (string, error) {
    // 转换地址为校验和格式
    // 构建交易
    // 签名并发送交易
    // 返回交易哈希
}
```

#### 4.3 销毁功能

```go
func (bc *Blockchain) Burn(fromAddress string, amount *big.Int) (string, error) {
    // 转换地址为校验和格式
    // 构建交易
    // 签名并发送交易
    // 返回交易哈希
}
```

### 5. 交易监控（Go 版本）

Go 后端服务通过轮询方式监控链上交易状态：

```go
func (bc *Blockchain) GetReceipt(txHash string) (*types.Receipt, error) {
    hash := common.HexToHash(txHash)
    return bc.client.TransactionReceipt(context.Background(), hash)
}
```

### 6. 金额转换（Go 版本）

系统使用 6 位小数精度（与 USDC 一致）：

```go
func (bc *Blockchain) ToUnits(amount decimal.Decimal) *big.Int {
    factor := decimal.New(10, int32(bc.tokenDecimals))
    result := amount.Mul(factor)
    return result.BigInt()
}```

## 合约安全考虑

### 1. 角色管理

- 部署后应谨慎管理 `MINTER_ROLE` 和 `PAUSER_ROLE`
- 生产环境中应使用多重签名钱包管理这些角色
- 定期审计角色持有者列表

### 2. 权限控制

- 所有铸造和销毁操作都必须经过严格的身份验证
- 后端应实现多重审批机制
- 记录所有铸造和销毁操作的审计日志

### 3. 合约升级

- 当前合约不支持升级，如需升级功能需重新部署
- 考虑使用代理合约模式实现可升级性

## 测试与验证

### 1. 单元测试

合约包含基本的单元测试，位于 `contracts/test/` 目录：

```javascript
describe("USDCMock", function () {
  it("Should mint tokens", async function () {
    // 测试铸造功能
  });

  it("Should burn tokens", async function () {
    // 测试销毁功能
  });

  it("Should pause and unpause", async function () {
    // 测试暂停功能
  });
});
```

### 2. 集成测试

后端包含与合约交互的集成测试：

1. 铸造代币并验证余额增加
2. 销毁代币并验证余额减少
3. 测试暂停状态下无法转账
4. 验证权限控制有效性

## 生产环境建议

### 1. 私钥管理

- 使用硬件安全模块（HSM）或密钥管理服务（KMS）
- 避免在代码或配置文件中硬编码私钥
- 实现密钥轮换机制

### 2. 多重签名

- 使用 Gnosis Safe 或类似方案实现多重签名
- 设置至少 2/3 或 3/5 的签名要求
- 定期轮换签名者

### 3. 监控告警

- 监控所有铸造和销毁操作
- 设置异常交易金额告警
- 监控合约暂停状态变化

### 4. 审计日志

- 记录所有链上交易的详细信息
- 保存交易哈希与业务操作的映射关系
- 实现合规报告生成功能

## 常见问题与解决方案

### 1. 交易失败

**可能原因**：
- 私钥配置错误
- 余额不足支付 gas 费用
- 合约地址配置错误
- 网络连接问题

**解决方案**：
- 验证私钥和合约地址配置
- 确保管理员账户有足够的 ETH 余额
- 检查网络连接状态
- 查看交易回执获取详细错误信息

### 2. 权限不足

**可能原因**：
- 调用地址未被授予相应角色
- 角色被撤销
- 合约地址配置错误

**解决方案**：
- 验证调用地址的角色权限
- 重新授予相应角色
- 检查合约地址配置

### 3. 金额精度问题

**可能原因**：
- 前端与后端精度不一致
- 合约精度设置错误
- 计算过程中出现精度丢失

**解决方案**：
- 统一使用 6 位小数精度
- 在所有计算中使用 Decimal 类型
- 验证金额转换逻辑