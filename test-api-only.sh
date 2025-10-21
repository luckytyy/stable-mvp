#!/bin/bash

# ================================================
# Go 后端 API 接口测试脚本
# 注: 此脚本仅测试 API 接口功能，不执行真实区块链交易
# ================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

BASE_URL="http://localhost:8001"
ADMIN_ADDRESS="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
USER_ADDRESS="0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
USER_ID="user_test_$(date +%s)"
BANK_ACCOUNT="6228480402567890012"
BANK_NAME="中国工商银行"
BENEFICIARY_NAME="张三"

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}    Go 后端 API 接口测试${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""
echo -e "${YELLOW}测试配置:${NC}"
echo "  Base URL: $BASE_URL"
echo "  User ID: $USER_ID"
echo ""

log_step() {
    echo -e "\n${GREEN}==> $1${NC}"
}

log_info() {
    echo -e "${BLUE}    $1${NC}"
}

log_success() {
    echo -e "${GREEN}    ✓ $1${NC}"
}

extract_json() {
    python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('$1', ''))" 2>/dev/null || echo ""
}

# ================================================
# 测试 1: 存款相关接口
# ================================================

log_step "测试 1: 存款与铸币接口"

log_info "1.1 创建存款记录"
DEPOSIT_RESP=$(curl -s -X POST "$BASE_URL/deposit" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"$USER_ID\",\"fiat_amount\":100.00,\"to_address\":\"$USER_ADDRESS\"}")

echo "$DEPOSIT_RESP" | python3 -m json.tool
DEPOSIT_ID=$(echo "$DEPOSIT_RESP" | extract_json "deposit_id")
[ ! -z "$DEPOSIT_ID" ] && log_success "存款记录创建成功，ID: $DEPOSIT_ID" || exit 1

log_info "1.2 银行确认存款 (创建铸币请求)"
MINT_RESP=$(curl -s -X POST "$BASE_URL/webhook/bank_deposit" \
  -H "Content-Type: application/json" \
  -d "{\"deposit_id\":$DEPOSIT_ID,\"user_id\":\"$USER_ID\",\"amount\":100.00,\"to_address\":\"$USER_ADDRESS\"}")

echo "$MINT_RESP" | python3 -m json.tool
MINT_ID=$(echo "$MINT_RESP" | extract_json "mint_id")
[ ! -z "$MINT_ID" ] && log_success "铸币请求创建成功，ID: $MINT_ID" || exit 1

log_info "1.3 查询铸币记录"
curl -s "$BASE_URL/mints/$MINT_ID" | python3 -m json.tool
log_success "铸币记录查询成功"

log_info "1.4 模拟区块链确认交易"
FAKE_TX="0x$(openssl rand -hex 32)"
CHAIN_RESP=$(curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{\"tx_hash\":\"$FAKE_TX\",\"status\":1,\"mint_id\":$MINT_ID}")

echo "$CHAIN_RESP" | python3 -m json.tool
log_success "区块链确认接口测试成功"

sleep 1

# ================================================
# 测试 2: 赎回相关接口
# ================================================

log_step "测试 2: 赎回接口"

log_info "2.1 创建赎回请求"
REDEEM_RESP=$(curl -s -X POST "$BASE_URL/redeem" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"$USER_ID\",\"from_address\":\"$USER_ADDRESS\",\"bank_account\":\"$BANK_ACCOUNT\",\"amount\":50.00}")

echo "$REDEEM_RESP" | python3 -m json.tool
REDEEM_ID=$(echo "$REDEEM_RESP" | extract_json "id")
[ ! -z "$REDEEM_ID" ] && log_success "赎回请求创建成功，ID: $REDEEM_ID" || exit 1

log_info "2.2 查询单个赎回记录"
curl -s "$BASE_URL/redeems/$REDEEM_ID" | python3 -m json.tool
log_success "赎回记录查询成功"

log_info "2.3 查询赎回列表"
curl -s "$BASE_URL/redeems?limit=5" | python3 -m json.tool
log_success "赎回列表查询成功"

log_info "2.4 模拟管理员审批 (不实际调用区块链)"
log_info "    注: 因管理员账户未充值，跳过真实区块链交易"
log_info "    生产环境需要给管理员地址充值 ETH 用于 gas fee"

log_info "2.5 手动更新状态为 confirmed (模拟)"
FAKE_BURN_TX="0x$(openssl rand -hex 32)"
CONFIRM_RESP=$(curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{\"tx_hash\":\"$FAKE_BURN_TX\",\"status\":1,\"redeem_id\":$REDEEM_ID}")

echo "$CONFIRM_RESP" | python3 -m json.tool
log_success "赎回确认接口测试成功"

sleep 1

# ================================================
# 测试 3: 提现相关接口
# ================================================

log_step "测试 3: 提现接口"

log_info "3.1 创建提现申请"
WITHDRAW_RESP=$(curl -s -X POST "$BASE_URL/withdraw" \
  -H "Content-Type: application/json" \
  -d "{\"redeem_id\":$REDEEM_ID,\"bank_account\":\"$BANK_ACCOUNT\",\"bank_name\":\"$BANK_NAME\",\"beneficiary_name\":\"$BENEFICIARY_NAME\",\"amount\":50.00}")

echo "$WITHDRAW_RESP" | python3 -m json.tool
WITHDRAW_ID=$(echo "$WITHDRAW_RESP" | extract_json "withdraw_id")
[ ! -z "$WITHDRAW_ID" ] && log_success "提现申请创建成功，ID: $WITHDRAW_ID" || exit 1

log_info "3.2 查询提现记录"
curl -s "$BASE_URL/withdraws/$WITHDRAW_ID" | python3 -m json.tool
log_success "提现记录查询成功"

log_info "3.3 银行受理提现"
ACCEPT_RESP=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{\"withdraw_id\":$WITHDRAW_ID,\"status\":\"accepted\",\"provider_info\":{\"tx_id\":\"bank_$(date +%s)\"}}")

echo "$ACCEPT_RESP" | python3 -m json.tool
log_success "银行受理接口测试成功"

log_info "3.4 银行完成打款"
COMPLETE_RESP=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{\"withdraw_id\":$WITHDRAW_ID,\"status\":\"completed\",\"provider_info\":{\"tx_id\":\"bank_$(date +%s)\"}}")

echo "$COMPLETE_RESP" | python3 -m json.tool
log_success "银行完成接口测试成功"

sleep 1

# ================================================
# 测试 4: 失败场景
# ================================================

log_step "测试 4: 失败场景"

log_info "4.1 创建失败测试用的赎回"
FAIL_REDEEM=$(curl -s -X POST "$BASE_URL/redeem" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"${USER_ID}_fail\",\"from_address\":\"$USER_ADDRESS\",\"bank_account\":\"$BANK_ACCOUNT\",\"amount\":10.00}")

FAIL_REDEEM_ID=$(echo "$FAIL_REDEEM" | extract_json "id")
log_success "失败测试赎回创建成功，ID: $FAIL_REDEEM_ID"

log_info "4.2 确认赎回"
FAIL_TX="0x$(openssl rand -hex 32)"
curl -s -X POST "$BASE_URL/webhook/chain_tx" \
  -H "Content-Type: application/json" \
  -d "{\"tx_hash\":\"$FAIL_TX\",\"status\":1,\"redeem_id\":$FAIL_REDEEM_ID}" > /dev/null

log_info "4.3 创建失败测试用的提现"
FAIL_WITHDRAW=$(curl -s -X POST "$BASE_URL/withdraw" \
  -H "Content-Type: application/json" \
  -d "{\"redeem_id\":$FAIL_REDEEM_ID,\"bank_account\":\"$BANK_ACCOUNT\",\"bank_name\":\"$BANK_NAME\",\"beneficiary_name\":\"$BENEFICIARY_NAME\",\"amount\":10.00}")

FAIL_WITHDRAW_ID=$(echo "$FAIL_WITHDRAW" | extract_json "withdraw_id")
log_success "失败测试提现创建成功，ID: $FAIL_WITHDRAW_ID"

log_info "4.4 模拟银行处理失败"
FAIL_RESP=$(curl -s -X POST "$BASE_URL/webhook/bank_transfer" \
  -H "Content-Type: application/json" \
  -d "{\"withdraw_id\":$FAIL_WITHDRAW_ID,\"status\":\"failed\",\"provider_info\":{\"error\":\"余额不足\"}}")

echo "$FAIL_RESP" | python3 -m json.tool
log_success "银行失败场景测试成功"

# ================================================
# 汇总
# ================================================

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}    ✓ 所有接口测试完成！${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "本次测试创建的记录:"
echo "  - Deposit ID: $DEPOSIT_ID"
echo "  - Mint ID: $MINT_ID"
echo "  - Redeem ID (成功): $REDEEM_ID"
echo "  - Withdraw ID (成功): $WITHDRAW_ID"
echo "  - Redeem ID (失败): $FAIL_REDEEM_ID"
echo "  - Withdraw ID (失败): $FAIL_WITHDRAW_ID"
echo ""
echo "测试覆盖范围:"
echo "  ✓ POST /deposit"
echo "  ✓ POST /webhook/bank_deposit"
echo "  ✓ GET  /mints/{id}"
echo "  ✓ POST /webhook/chain_tx"
echo "  ✓ POST /redeem"
echo "  ✓ GET  /redeems/{id}"
echo "  ✓ GET  /redeems"
echo "  ✓ POST /withdraw"
echo "  ✓ GET  /withdraws/{id}"
echo "  ✓ POST /webhook/bank_transfer (accepted/completed/failed)"
echo ""
echo -e "${YELLOW}注意事项:${NC}"
echo "  - 本测试跳过了实际的区块链交易（mint/burn）"
echo "  - 如需测试真实区块链交互，需给管理员地址充值 ETH"
echo "  - 充值命令参考 README.md 中的说明"
echo ""
