package config

import (
	"log"
	"os"
	"strconv"
)

type Config struct {
	DatabaseURL     string
	ETHNodeURL      string
	ChainID         int
	PrivateKey      string
	TokenAddress    string
	TokenDecimals   int
	ABIPath         string
	PollInterval    int
}

func Load() *Config {
	cfg := &Config{
		DatabaseURL:   getEnv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/postgres?sslmode=disable"),
		ETHNodeURL:    getEnv("ETH_NODE_URL", "http://node:8545"),
		ChainID:       getEnvInt("CHAIN_ID", 31337),
		PrivateKey:    getEnv("PRIVATE_KEY", ""),
		TokenAddress:  getEnv("TOKEN_ADDRESS", ""),
		TokenDecimals: getEnvInt("TOKEN_DECIMALS", 6),
		ABIPath:       getEnv("ABI_PATH", "/app/abi/USDCMock.abi.json"),
		PollInterval:  getEnvInt("POLL_INTERVAL_SECONDS", 3),
	}

	if cfg.PrivateKey == "" {
		log.Println("WARNING: PRIVATE_KEY not set")
	}
	if cfg.TokenAddress == "" {
		log.Println("WARNING: TOKEN_ADDRESS not set")
	}

	return cfg
}

func getEnv(key, defaultVal string) string {
	if val := os.Getenv(key); val != "" {
		return val
	}
	return defaultVal
}

func getEnvInt(key string, defaultVal int) int {
	if val := os.Getenv(key); val != "" {
		if i, err := strconv.Atoi(val); err == nil {
			return i
		}
	}
	return defaultVal
}
