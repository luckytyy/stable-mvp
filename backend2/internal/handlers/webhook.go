package handlers

import (
	"net/http"
	"stable-mvp-backend/internal/database"
	"stable-mvp-backend/internal/models"

	"github.com/gin-gonic/gin"
)

type BankDepositPayload struct {
	UserID    string  `json:"user_id" binding:"required"`
	Amount    float64 `json:"amount" binding:"required"`
	ToAddress string  `json:"to_address" binding:"required"`
	DepositID *int    `json:"deposit_id"`
}

type ChainTxPayload struct {
	TxHash   string `json:"tx_hash" binding:"required"`
	Status   int    `json:"status" binding:"required"`
	MintID   *int   `json:"mint_id"`
	RedeemID *int   `json:"redeem_id"`
}

type BankNotifyPayload struct {
	WithdrawID   int                `json:"withdraw_id" binding:"required"`
	Status       string             `json:"status" binding:"required"`
	ProviderInfo models.JSONB       `json:"provider_info"`
}

func BankDepositWebhook(c *gin.Context) {
	var payload BankDepositPayload
	if err := c.ShouldBindJSON(&payload); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var deposit models.Deposit
	if payload.DepositID != nil {
		if err := database.DB.First(&deposit, *payload.DepositID).Error; err != nil {
			c.JSON(http.StatusNotFound, gin.H{"error": "deposit not found"})
			return
		}
		deposit.Status = models.DepositConfirmed
		database.DB.Save(&deposit)
	} else {
		deposit = models.Deposit{
			UserID:     payload.UserID,
			FiatAmount: payload.Amount,
			Status:     models.DepositConfirmed,
			ExtraInfo:  models.JSONB{"to_address": payload.ToAddress},
		}
		database.DB.Create(&deposit)
	}

	mint := models.Mint{
		DepositID: &deposit.ID,
		ToAddress: payload.ToAddress,
		Amount:    payload.Amount,
		Status:    models.MintRequested,
	}
	database.DB.Create(&mint)

	log := models.TransactionLog{
		Action:      "deposit_confirmed_and_mint_requested",
		ReferenceID: &mint.ID,
		Detail:      models.JSONB{"deposit_id": deposit.ID},
	}
	database.DB.Create(&log)

	c.JSON(http.StatusOK, gin.H{
		"deposit_id":  deposit.ID,
		"mint_id":     mint.ID,
		"mint_status": mint.Status,
	})
}

func ChainTxWebhook(c *gin.Context) {
	var payload ChainTxPayload
	if err := c.ShouldBindJSON(&payload); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	if payload.MintID != nil {
		var mint models.Mint
		if err := database.DB.First(&mint, *payload.MintID).Error; err != nil {
			c.JSON(http.StatusNotFound, gin.H{"error": "mint not found"})
			return
		}

		var deposit models.Deposit
		database.DB.First(&deposit, mint.DepositID)

		if payload.Status == 1 {
			mint.Status = models.MintConfirmed
			deposit.Status = models.DepositMinted
		} else {
			mint.Status = models.MintFailed
			deposit.Status = models.DepositFailed
		}
		database.DB.Save(&mint)
		database.DB.Save(&deposit)

		c.JSON(http.StatusOK, gin.H{"ok": true, "type": "mint", "status": mint.Status})
		return
	}

	if payload.RedeemID != nil {
		var redeem models.Redeem
		if err := database.DB.First(&redeem, *payload.RedeemID).Error; err != nil {
			c.JSON(http.StatusNotFound, gin.H{"error": "redeem not found"})
			return
		}

		if payload.Status == 1 {
			redeem.Status = models.RedeemConfirmed
		} else {
			redeem.Status = models.RedeemFailed
		}
		database.DB.Save(&redeem)

		c.JSON(http.StatusOK, gin.H{"ok": true, "type": "redeem", "status": redeem.Status})
		return
	}

	c.JSON(http.StatusBadRequest, gin.H{"error": "Missing mint_id or redeem_id"})
}

func BankTransferWebhook(c *gin.Context) {
	var payload BankNotifyPayload
	if err := c.ShouldBindJSON(&payload); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var withdraw models.Withdraw
	if err := database.DB.First(&withdraw, payload.WithdrawID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "withdraw not found"})
		return
	}

	switch payload.Status {
	case "accepted":
		withdraw.Status = models.WithdrawConfirmed
		withdraw.ProviderInfo = payload.ProviderInfo
	case "completed":
		withdraw.Status = models.WithdrawCompleted
		if payload.ProviderInfo != nil {
			withdraw.ProviderInfo = payload.ProviderInfo
		}
		var redeem models.Redeem
		if database.DB.First(&redeem, withdraw.RedeemID).Error == nil {
			redeem.Status = models.RedeemCompleted
			database.DB.Save(&redeem)
		}
	case "failed":
		withdraw.Status = models.WithdrawFailed
		if payload.ProviderInfo != nil {
			withdraw.ProviderInfo = payload.ProviderInfo
		}
	default:
		c.JSON(http.StatusBadRequest, gin.H{"error": "unknown status"})
		return
	}

	database.DB.Save(&withdraw)

	c.JSON(http.StatusOK, gin.H{
		"withdraw_id": withdraw.ID,
		"status":      withdraw.Status,
	})
}
