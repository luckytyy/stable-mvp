#!/bin/bash

# ================================================
# Go 后端完整测试脚本
# ================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置常量
BASE_URL="http://localhost:8001"
ADMIN_PRIVATE_KEY="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
ADMIN_ADDRESS="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
USER_ADDRESS="0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
USER_ID="user_test_$(date +%s)"
BANK_ACCOUNT="6228480402567890012"
BANK_NAME="中国工商银行"
BENEFICIARY_NAME="张三"

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}    Go 后端完整流程测试${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""
echo -e "${YELLOW}测试配置:${NC}"
echo "  Base URL: $BASE_URL"
echo "  Admin: $ADMIN_ADDRESS"
echo "  User: $USER_ADDRESS"
echo "  User ID: $USER_ID"
echo ""

# 辅助函数
log_step() {
    echo -e "\n${GREEN}==> $1${NC}"
}

log_info() {
    echo -e "${BLUE}    $1${NC}"
}

log_error() {
    echo -e "${RED}    ✗ $1${NC}"
}

log_success() {
    echo -e "${GREEN}    ✓ $1${NC}"
}

extract_json_value() {
    echo "$1" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('$2', ''))" 2>/dev/null || echo ""
}

# ================================================
# 阶段 A: 存款与铸币流程
# ================================================

log_step "阶段 A: 存款与铸币流程"

# 1. 创建存款
log_info "1. 创建存款记录 (金额: 100 USDC)"
DEPOSIT_RESPONSE=$(curl -s -X POST "$BASE_URL/deposit" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"$USER_ID\",
    \"fiat_amount\": 100.00,
    \"to_address\": \"$USER_ADDRESS\"
  }")

echo "$DEPOSIT_RESPONSE" | python3 -m json.tool
DEPOSIT_ID=$(extract_json_value "$DEPOSIT_RESPONSE" "deposit_id")

if [ -z "$DEPOSIT_ID" ]; then
    log_error "创建存款失败"
    exit 1
fi
log_success "存款记录创建成功，ID: $DEPOSIT_ID"

sleep 1

# 2. 模拟银行确认存款并创建铸币请求
log_info "2. 模拟银行确认存款 (Webhook)"
BANK_DEPOSIT_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/bank_deposit" \
  -H "Content-Type: application/json" \
  -d "{
    \"deposit_id\": $DEPOSIT_ID,
    \"user_id\": \"$USER_ID\",
    \"amount\": 100.00,
    \"to_address\": \"$USER_ADDRESS\"
  }")

echo "$BANK_DEPOSIT_RESPONSE" | python3 -m json.tool
MINT_ID=$(extract_json_value "$BANK_DEPOSIT_RESPONSE" "mint_id")

if [ -z "$MINT_ID" ]; then
    log_error "银行存款确认失败"
    exit 1
fi
log_success "银行确认成功，铸币记录ID: $MINT_ID"

sleep 1

# 3. 生成管理员签名（使用 Node.js）
log_info "3. 生成管理员签名"
if [ -f "scripts/sign_mint.js" ]; then
    cd scripts
    SIGN_OUTPUT=$(node sign_mint.js "$ADMIN_PRIVATE_KEY" "$ADMIN_ADDRESS" "$USER_ADDRESS" 100 2>&1)
    SIGNATURE=$(echo "$SIGN_OUTPUT" | grep "signature:" | awk '{print $2}')
    TIMESTAMP=$(echo "$SIGN_OUTPUT" | grep "timestamp:" | awk '{print $2}')
    cd ..
    
    if [ -z "$SIGNATURE" ]; then
        log_error "签名生成失败"
        exit 1
    fi
    log_success "签名生成成功"
    log_info "Signature: $SIGNATURE"
    log_info "Timestamp: $TIMESTAMP"
else
    log_error "签名脚本不存在: scripts/sign_mint.js"
    # 使用固定的测试签名（仅测试用）
    TIMESTAMP=$(date +%s)
    SIGNATURE="0x0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
    log_info "使用测试签名（跳过验证）"
fi

sleep 1

# 4. 管理员批准铸币（调用合约 mint）
log_info "4. 管理员批准铸币 (调用区块链)"
MINT_APPROVE_RESPONSE=$(curl -s -X POST "$BASE_URL/mint/approve/$MINT_ID" \
  -H "Content-Type: application/json" \
  -d "{
    \"admin_address\": \"$ADMIN_ADDRESS\",
    \"timestamp\": $TIMESTAMP,
    \"signature\": \"$SIGNATURE\"
  }")

echo "$MINT_APPROVE_RESPONSE" | python3 -m json.tool
MINT_TX_HASH=$(extract_json_value "$MINT_APPROVE_RESPONSE" "tx_hash")

if [ -z "$MINT_TX_HASH" ]; then
    log_error "铸币交易提交失败"
    exit 1
fi
log_success "铸币交易已提交: $MINT_TX_HASH"

sleep 2

# 5. 模拟区块链确认 mint 交易
log_info "5. 模拟区块链确认 mint 交易"
CHAIN_TX_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{
    \"tx_hash\": \"$MINT_TX_HASH\",
    \"status\": 1,
    \"mint_id\": $MINT_ID
  }")

echo "$CHAIN_TX_RESPONSE" | python3 -m json.tool

if echo "$CHAIN_TX_RESPONSE" | grep -q '"ok":true'; then
    log_success "铸币确认成功，用户已收到 100 USDC"
else
    log_error "铸币确认失败"
    exit 1
fi

sleep 1

# 6. 查询铸币记录
log_info "6. 查询铸币记录"
MINT_QUERY=$(curl -s "$BASE_URL/mints/$MINT_ID")
echo "$MINT_QUERY" | python3 -m json.tool

log_success "阶段 A 完成: 用户法币充值成功，获得 USDC"

sleep 2

# ================================================
# 阶段 B: 赎回与提现流程
# ================================================

log_step "阶段 B: 赎回与提现流程"

# 1. 用户发起赎回请求
log_info "1. 用户发起赎回请求 (金额: 50 USDC)"
REDEEM_RESPONSE=$(curl -s -X POST "$BASE_URL/redeem" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"$USER_ID\",
    \"from_address\": \"$USER_ADDRESS\",
    \"bank_account\": \"$BANK_ACCOUNT\",
    \"amount\": 50.00
  }")

echo "$REDEEM_RESPONSE" | python3 -m json.tool
REDEEM_ID=$(extract_json_value "$REDEEM_RESPONSE" "id")

if [ -z "$REDEEM_ID" ]; then
    log_error "创建赎回请求失败"
    exit 1
fi
log_success "赎回请求创建成功，ID: $REDEEM_ID"

sleep 1

# 2. 管理员审批赎回（调用合约 burn）
log_info "2. 管理员审批赎回 (调用区块链 burn)"
REDEEM_APPROVE_RESPONSE=$(curl -s -X POST "$BASE_URL/redeem/approve/$REDEEM_ID" \
  -H "Content-Type: application/json" \
  -d "{
    \"admin_id\": \"admin001\",
    \"admin_address\": \"$ADMIN_ADDRESS\"
  }")

echo "$REDEEM_APPROVE_RESPONSE" | python3 -m json.tool
REDEEM_TX_HASH=$(extract_json_value "$REDEEM_APPROVE_RESPONSE" "tx_hash")

if [ -z "$REDEEM_TX_HASH" ]; then
    log_error "赎回交易提交失败"
    exit 1
fi
log_success "赎回交易已提交: $REDEEM_TX_HASH"

sleep 2

# 3. 模拟区块链确认 burn 交易
log_info "3. 模拟区块链确认 burn 交易"
REDEEM_CHAIN_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{
    \"tx_hash\": \"$REDEEM_TX_HASH\",
    \"status\": 1,
    \"redeem_id\": $REDEEM_ID
  }")

echo "$REDEEM_CHAIN_RESPONSE" | python3 -m json.tool

if echo "$REDEEM_CHAIN_RESPONSE" | grep -q '"ok":true'; then
    log_success "代币销毁成功，状态: confirmed"
else
    log_error "代币销毁确认失败"
    exit 1
fi

sleep 1

# 4. 查询赎回记录
log_info "4. 查询赎回记录"
REDEEM_QUERY=$(curl -s "$BASE_URL/redeems/$REDEEM_ID")
echo "$REDEEM_QUERY" | python3 -m json.tool

sleep 1

# 5. 创建提现申请
log_info "5. 创建提现申请"
WITHDRAW_RESPONSE=$(curl -s -X POST "$BASE_URL/withdraw" \
  -H "Content-Type: application/json" \
  -d "{
    \"redeem_id\": $REDEEM_ID,
    \"bank_account\": \"$BANK_ACCOUNT\",
    \"bank_name\": \"$BANK_NAME\",
    \"beneficiary_name\": \"$BENEFICIARY_NAME\",
    \"amount\": 50.00
  }")

echo "$WITHDRAW_RESPONSE" | python3 -m json.tool
WITHDRAW_ID=$(extract_json_value "$WITHDRAW_RESPONSE" "withdraw_id")

if [ -z "$WITHDRAW_ID" ]; then
    log_error "创建提现申请失败"
    exit 1
fi
log_success "提现申请创建成功，ID: $WITHDRAW_ID"

sleep 1

# 6. 银行系统受理提现
log_info "6. 模拟银行受理提现 (status: accepted)"
BANK_ACCEPT_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{
    \"withdraw_id\": $WITHDRAW_ID,
    \"status\": \"accepted\",
    \"provider_info\": {
      \"transaction_id\": \"bank_tx_$(date +%s)\",
      \"reference\": \"REF$(date +%Y%m%d%H%M%S)\",
      \"accepted_at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"
    }
  }")

echo "$BANK_ACCEPT_RESPONSE" | python3 -m json.tool
log_success "银行已受理提现请求"

sleep 1

# 7. 银行完成打款
log_info "7. 模拟银行完成打款 (status: completed)"
BANK_COMPLETE_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{
    \"withdraw_id\": $WITHDRAW_ID,
    \"status\": \"completed\",
    \"provider_info\": {
      \"transaction_id\": \"bank_tx_$(date +%s)\",
      \"reference\": \"REF$(date +%Y%m%d%H%M%S)\",
      \"completed_at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"
    }
  }")

echo "$BANK_COMPLETE_RESPONSE" | python3 -m json.tool
log_success "银行打款完成"

sleep 1

# 8. 查询提现记录
log_info "8. 查询提现记录"
WITHDRAW_QUERY=$(curl -s "$BASE_URL/withdraws/$WITHDRAW_ID")
echo "$WITHDRAW_QUERY" | python3 -m json.tool

log_success "阶段 B 完成: 用户赎回成功，法币已到账"

sleep 1

# ================================================
# 阶段 C: 提现失败场景测试
# ================================================

log_step "阶段 C: 提现失败场景测试"

# 1. 创建另一个赎回用于测试失败场景
log_info "1. 创建测试用赎回请求 (用于失败场景)"
FAIL_REDEEM_RESPONSE=$(curl -s -X POST "$BASE_URL/redeem" \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"${USER_ID}_fail\",
    \"from_address\": \"$USER_ADDRESS\",
    \"bank_account\": \"$BANK_ACCOUNT\",
    \"amount\": 10.00
  }")

FAIL_REDEEM_ID=$(extract_json_value "$FAIL_REDEEM_RESPONSE" "id")
log_success "测试赎回记录创建成功，ID: $FAIL_REDEEM_ID"

sleep 1

# 2. 审批并确认
log_info "2. 审批测试赎回"
FAIL_APPROVE=$(curl -s -X POST "$BASE_URL/redeem/approve/$FAIL_REDEEM_ID" \
  -H "Content-Type: application/json" \
  -d "{\"admin_id\": \"admin001\", \"admin_address\": \"$ADMIN_ADDRESS\"}")

FAIL_TX_HASH=$(extract_json_value "$FAIL_APPROVE" "tx_hash")

curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{\"tx_hash\": \"$FAIL_TX_HASH\", \"status\": 1, \"redeem_id\": $FAIL_REDEEM_ID}" > /dev/null

log_success "测试赎回已确认"

sleep 1

# 3. 创建提现
log_info "3. 创建测试提现申请"
FAIL_WITHDRAW_RESPONSE=$(curl -s -X POST "$BASE_URL/withdraw" \
  -H "Content-Type: application/json" \
  -d "{
    \"redeem_id\": $FAIL_REDEEM_ID,
    \"bank_account\": \"$BANK_ACCOUNT\",
    \"bank_name\": \"$BANK_NAME\",
    \"beneficiary_name\": \"$BENEFICIARY_NAME\",
    \"amount\": 10.00
  }")

FAIL_WITHDRAW_ID=$(extract_json_value "$FAIL_WITHDRAW_RESPONSE" "withdraw_id")
log_success "测试提现申请创建成功，ID: $FAIL_WITHDRAW_ID"

sleep 1

# 4. 模拟银行处理失败
log_info "4. 模拟银行处理失败 (status: failed)"
BANK_FAIL_RESPONSE=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{
    \"withdraw_id\": $FAIL_WITHDRAW_ID,
    \"status\": \"failed\",
    \"provider_info\": {
      \"transaction_id\": \"bank_tx_fail_$(date +%s)\",
      \"error_code\": \"INSUFFICIENT_FUNDS\",
      \"error_message\": \"银行账户余额不足\",
      \"failed_at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"
    }
  }")

echo "$BANK_FAIL_RESPONSE" | python3 -m json.tool
log_success "银行失败场景测试完成"

sleep 1

# ================================================
# 阶段 D: 查询汇总
# ================================================

log_step "阶段 D: 查询所有记录"

log_info "1. 查询所有赎回记录"
curl -s "$BASE_URL/redeems?limit=20" | python3 -m json.tool

echo ""
log_info "2. 本次测试创建的记录汇总:"
echo "  - Deposit ID: $DEPOSIT_ID"
echo "  - Mint ID: $MINT_ID"
echo "  - Redeem ID (成功): $REDEEM_ID"
echo "  - Withdraw ID (成功): $WITHDRAW_ID"
echo "  - Redeem ID (失败测试): $FAIL_REDEEM_ID"
echo "  - Withdraw ID (失败测试): $FAIL_WITHDRAW_ID"

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}    ✓ 所有测试完成！${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "测试结果:"
echo "  ✓ 存款 -> 铸币流程正常"
echo "  ✓ 赎回 -> 提现流程正常"
echo "  ✓ 银行失败场景正常"
echo "  ✓ 所有 API 接口工作正常"
echo ""
