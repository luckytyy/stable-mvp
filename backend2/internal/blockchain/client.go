package blockchain

import (
	"context"
	"crypto/ecdsa"
	"encoding/json"
	"fmt"
	"io/ioutil"
	"log"
	"math/big"
	"stable-mvp-backend/internal/config"
	"strings"

	"github.com/ethereum/go-ethereum/accounts/abi"
	"github.com/ethereum/go-ethereum/accounts/abi/bind"
	"github.com/ethereum/go-ethereum/common"
	"github.com/ethereum/go-ethereum/core/types"
	"github.com/ethereum/go-ethereum/crypto"
	"github.com/ethereum/go-ethereum/ethclient"
)

type Client struct {
	client       *ethclient.Client
	chainID      *big.Int
	account      *ecdsa.PrivateKey
	accountAddr  common.Address
	tokenAddress common.Address
	tokenABI     abi.ABI
	decimals     int
}

var GlobalClient *Client

func Init(cfg *config.Config) error {
	client, err := ethclient.Dial(cfg.ETHNodeURL)
	if err != nil {
		return fmt.Errorf("failed to connect to ethereum node: %w", err)
	}

	chainID := big.NewInt(int64(cfg.ChainID))

	var account *ecdsa.PrivateKey
	var accountAddr common.Address
	if cfg.PrivateKey != "" {
		privateKey := strings.TrimPrefix(cfg.PrivateKey, "0x")
		account, err = crypto.HexToECDSA(privateKey)
		if err != nil {
			return fmt.Errorf("failed to parse private key: %w", err)
		}
		publicKey := account.Public()
		publicKeyECDSA, ok := publicKey.(*ecdsa.PublicKey)
		if !ok {
			return fmt.Errorf("error casting public key to ECDSA")
		}
		accountAddr = crypto.PubkeyToAddress(*publicKeyECDSA)
		log.Printf("Loaded account: %s", accountAddr.Hex())
	}

	var tokenAddress common.Address
	var tokenABI abi.ABI
	if cfg.TokenAddress != "" {
		tokenAddress = common.HexToAddress(cfg.TokenAddress)

		abiBytes, err := ioutil.ReadFile(cfg.ABIPath)
		if err != nil {
			return fmt.Errorf("failed to read ABI file: %w", err)
		}

		var abiData interface{}
		if err := json.Unmarshal(abiBytes, &abiData); err != nil {
			return fmt.Errorf("failed to parse ABI JSON: %w", err)
		}

		var abiString string
		switch v := abiData.(type) {
		case []interface{}:
			abiBytes, _ = json.Marshal(v)
			abiString = string(abiBytes)
		case map[string]interface{}:
			if abiArray, ok := v["abi"]; ok {
				abiBytes, _ = json.Marshal(abiArray)
				abiString = string(abiBytes)
			} else {
				return fmt.Errorf("ABI file is a map but has no 'abi' key")
			}
		default:
			return fmt.Errorf("unknown ABI format")
		}

		tokenABI, err = abi.JSON(strings.NewReader(abiString))
		if err != nil {
			return fmt.Errorf("failed to parse ABI: %w", err)
		}

		log.Printf("Loaded token contract: %s", tokenAddress.Hex())
	}

	GlobalClient = &Client{
		client:       client,
		chainID:      chainID,
		account:      account,
		accountAddr:  accountAddr,
		tokenAddress: tokenAddress,
		tokenABI:     tokenABI,
		decimals:     cfg.TokenDecimals,
	}

	log.Println("Blockchain client initialized successfully")
	return nil
}

func (c *Client) toUnits(amount float64) *big.Int {
	factor := new(big.Float).SetFloat64(1)
	for i := 0; i < c.decimals; i++ {
		factor.Mul(factor, big.NewFloat(10))
	}
	amountBig := new(big.Float).SetFloat64(amount)
	amountBig.Mul(amountBig, factor)
	result := new(big.Int)
	amountBig.Int(result)
	return result
}

func (c *Client) Mint(toAddress string, amount float64) (string, error) {
	if c.account == nil {
		return "", fmt.Errorf("account not configured")
	}
	if c.tokenAddress == (common.Address{}) {
		return "", fmt.Errorf("token contract not configured")
	}

	to := common.HexToAddress(toAddress)
	amountUnits := c.toUnits(amount)

	nonce, err := c.client.PendingNonceAt(context.Background(), c.accountAddr)
	if err != nil {
		return "", fmt.Errorf("failed to get nonce: %w", err)
	}

	gasPrice, err := c.client.SuggestGasPrice(context.Background())
	if err != nil {
		return "", fmt.Errorf("failed to get gas price: %w", err)
	}

	auth, err := bind.NewKeyedTransactorWithChainID(c.account, c.chainID)
	if err != nil {
		return "", fmt.Errorf("failed to create transactor: %w", err)
	}
	auth.Nonce = big.NewInt(int64(nonce))
	auth.Value = big.NewInt(0)
	auth.GasLimit = uint64(300000)
	auth.GasPrice = gasPrice

	input, err := c.tokenABI.Pack("mint", to, amountUnits)
	if err != nil {
		return "", fmt.Errorf("failed to pack mint data: %w", err)
	}

	tx := types.NewTransaction(nonce, c.tokenAddress, big.NewInt(0), 300000, gasPrice, input)
	signedTx, err := types.SignTx(tx, types.NewEIP155Signer(c.chainID), c.account)
	if err != nil {
		return "", fmt.Errorf("failed to sign transaction: %w", err)
	}

	err = c.client.SendTransaction(context.Background(), signedTx)
	if err != nil {
		return "", fmt.Errorf("failed to send transaction: %w", err)
	}

	return signedTx.Hash().Hex(), nil
}

func (c *Client) Burn(fromAddress string, amount float64) (string, error) {
	if c.account == nil {
		return "", fmt.Errorf("account not configured")
	}
	if c.tokenAddress == (common.Address{}) {
		return "", fmt.Errorf("token contract not configured")
	}

	from := common.HexToAddress(fromAddress)
	amountUnits := c.toUnits(amount)

	nonce, err := c.client.PendingNonceAt(context.Background(), c.accountAddr)
	if err != nil {
		return "", fmt.Errorf("failed to get nonce: %w", err)
	}

	gasPrice, err := c.client.SuggestGasPrice(context.Background())
	if err != nil {
		return "", fmt.Errorf("failed to get gas price: %w", err)
	}

	input, err := c.tokenABI.Pack("burn", from, amountUnits)
	if err != nil {
		return "", fmt.Errorf("failed to pack burn data: %w", err)
	}

	tx := types.NewTransaction(nonce, c.tokenAddress, big.NewInt(0), 300000, gasPrice, input)
	signedTx, err := types.SignTx(tx, types.NewEIP155Signer(c.chainID), c.account)
	if err != nil {
		return "", fmt.Errorf("failed to sign transaction: %w", err)
	}

	err = c.client.SendTransaction(context.Background(), signedTx)
	if err != nil {
		return "", fmt.Errorf("failed to send transaction: %w", err)
	}

	return signedTx.Hash().Hex(), nil
}

func (c *Client) GetReceipt(txHash string) (*types.Receipt, error) {
	hash := common.HexToHash(txHash)
	receipt, err := c.client.TransactionReceipt(context.Background(), hash)
	if err != nil {
		return nil, fmt.Errorf("failed to get receipt: %w", err)
	}
	return receipt, nil
}
