package models

import (
	"database/sql/driver"
	"encoding/json"
	"time"
)

type DepositStatus string

const (
	DepositPending   DepositStatus = "pending"
	DepositConfirmed DepositStatus = "confirmed"
	DepositMinted    DepositStatus = "minted"
	DepositFailed    DepositStatus = "failed"
)

type MintStatus string

const (
	MintRequested MintStatus = "requested"
	MintSubmitted MintStatus = "submitted"
	MintConfirmed MintStatus = "confirmed"
	MintFailed    MintStatus = "failed"
)

type RedeemStatus string

const (
	RedeemRequested RedeemStatus = "requested"
	RedeemSubmitted RedeemStatus = "submitted"
	RedeemConfirmed RedeemStatus = "confirmed"
	RedeemCompleted RedeemStatus = "completed"
	RedeemFailed    RedeemStatus = "failed"
)

type WithdrawStatus string

const (
	WithdrawPending   WithdrawStatus = "pending"
	WithdrawConfirmed WithdrawStatus = "confirmed"
	WithdrawCompleted WithdrawStatus = "completed"
	WithdrawFailed    WithdrawStatus = "failed"
)

type JSONB map[string]interface{}

func (j JSONB) Value() (driver.Value, error) {
	return json.Marshal(j)
}

func (j *JSONB) Scan(value interface{}) error {
	if value == nil {
		*j = make(JSONB)
		return nil
	}
	bytes, ok := value.([]byte)
	if !ok {
		return nil
	}
	return json.Unmarshal(bytes, j)
}

type Deposit struct {
	ID         int           `json:"id" gorm:"primaryKey"`
	UserID     string        `json:"user_id" gorm:"not null"`
	FiatAmount float64       `json:"fiat_amount" gorm:"type:numeric;not null"`
	Status     DepositStatus `json:"status" gorm:"type:varchar(50);default:'pending'"`
	CreatedAt  time.Time     `json:"created_at" gorm:"autoCreateTime"`
	ExtraInfo  JSONB         `json:"extra_info" gorm:"type:jsonb;default:'{}'"`
}

type Mint struct {
	ID        int        `json:"id" gorm:"primaryKey"`
	DepositID *int       `json:"deposit_id" gorm:"index"`
	ToAddress string     `json:"to_address" gorm:"not null"`
	Amount    float64    `json:"amount" gorm:"type:numeric;not null"`
	TxHash    *string    `json:"tx_hash"`
	Status    MintStatus `json:"status" gorm:"type:varchar(50);default:'requested'"`
	CreatedAt time.Time  `json:"created_at" gorm:"autoCreateTime"`
}

type Redeem struct {
	ID           int          `json:"id" gorm:"primaryKey"`
	UserID       string       `json:"user_id" gorm:"not null"`
	FromAddress  string       `json:"from_address" gorm:"not null"`
	BankAccount  string       `json:"bank_account" gorm:"not null"`
	Amount       float64      `json:"amount" gorm:"type:numeric;not null"`
	Status       RedeemStatus `json:"status" gorm:"type:varchar(50);default:'requested'"`
	TxHash       *string      `json:"tx_hash"`
	AdminID      *string      `json:"admin_id"`
	AdminAddress *string      `json:"admin_address"`
	ApprovedAt   *time.Time   `json:"approved_at"`
	CreatedAt    time.Time    `json:"created_at" gorm:"autoCreateTime"`
}

type Withdraw struct {
	ID              int            `json:"id" gorm:"primaryKey"`
	RedeemID        int            `json:"redeem_id" gorm:"not null;index"`
	UserID          string         `json:"user_id" gorm:"not null"`
	Amount          float64        `json:"amount" gorm:"type:numeric;not null"`
	BankAccount     string         `json:"bank_account" gorm:"not null"`
	BankName        *string        `json:"bank_name"`
	BeneficiaryName *string        `json:"beneficiary_name"`
	Status          WithdrawStatus `json:"status" gorm:"type:varchar(50);default:'pending'"`
	ProviderInfo    JSONB          `json:"provider_info" gorm:"type:jsonb;default:'{}'"`
	CreatedAt       time.Time      `json:"created_at" gorm:"autoCreateTime"`
}

type TransactionLog struct {
	ID          int       `json:"id" gorm:"primaryKey"`
	TxHash      *string   `json:"tx_hash"`
	Action      string    `json:"action"`
	ReferenceID *int      `json:"reference_id"`
	Detail      JSONB     `json:"detail" gorm:"type:jsonb;default:'{}'"`
	CreatedAt   time.Time `json:"created_at" gorm:"autoCreateTime"`
}

func (Deposit) TableName() string {
	return "deposits"
}

func (Mint) TableName() string {
	return "mints"
}

func (Redeem) TableName() string {
	return "redeems"
}

func (Withdraw) TableName() string {
	return "withdraws"
}

func (TransactionLog) TableName() string {
	return "transactions"
}
