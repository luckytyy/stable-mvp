#!/bin/bash

echo "初始化 Go 后端环境..."

cd backend2

export GOPROXY=https://goproxy.cn,direct
export GO111MODULE=on

echo "下载 Go 依赖..."
go mod download

echo "构建 Go 后端..."
go build -o bin/server ./cmd/server

echo "构建完成！可执行文件位于: backend2/bin/server"
echo ""
echo "运行方式："
echo "  1. 设置环境变量（或使用 .env 文件）"
echo "  2. 运行: ./backend2/bin/server"
