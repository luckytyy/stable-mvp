FROM golang:1.22-alpine AS builder

WORKDIR /build

RUN apk add --no-cache git gcc musl-dev

ENV GOPROXY=https://goproxy.cn,https://goproxy.io,https://proxy.golang.org,direct
ENV GO111MODULE=on

COPY go.mod go.sum ./
RUN go mod download

COPY . .

RUN CGO_ENABLED=1 GOOS=linux go build -o server ./cmd/server

FROM alpine:latest

WORKDIR /app

RUN apk add --no-cache ca-certificates

COPY --from=builder /build/server /app/server
COPY --from=builder /build/internal /app/internal

EXPOSE 8000

CMD ["/app/server"]
