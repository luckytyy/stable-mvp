#!/bin/bash

BASE_URL="http://localhost:8001"

echo "========================================="
echo "测试 Go 后端 API"
echo "========================================="
echo ""

echo "1. 测试健康检查 - 获取赎回列表"
curl -s "${BASE_URL}/redeems" | python3 -m json.tool
echo -e "\n"

echo "2. 创建存款记录"
DEPOSIT_RESPONSE=$(curl -s -X POST "${BASE_URL}/deposit" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user_001",
    "fiat_amount": 100.50,
    "to_address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
  }')
echo "$DEPOSIT_RESPONSE" | python3 -m json.tool
DEPOSIT_ID=$(echo "$DEPOSIT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('deposit_id', ''))")
echo -e "\n"

echo "3. 创建赎回申请"
REDEEM_RESPONSE=$(curl -s -X POST "${BASE_URL}/redeem" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user_001",
    "from_address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8",
    "bank_account": "6222021234567890",
    "amount": 50.25
  }')
echo "$REDEEM_RESPONSE" | python3 -m json.tool
REDEEM_ID=$(echo "$REDEEM_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', ''))")
echo -e "\n"

echo "4. 查询赎回记录"
if [ ! -z "$REDEEM_ID" ]; then
  curl -s "${BASE_URL}/redeems/${REDEEM_ID}" | python3 -m json.tool
else
  echo "跳过：未获取到 redeem_id"
fi
echo -e "\n"

echo "5. 查看所有赎回记录"
curl -s "${BASE_URL}/redeems?limit=10" | python3 -m json.tool
echo -e "\n"

echo "========================================="
echo "测试完成！"
echo "========================================="
