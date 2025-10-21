package handlers

import (
	"net/http"
	"stable-mvp-backend/internal/database"
	"stable-mvp-backend/internal/models"

	"github.com/gin-gonic/gin"
)

type WithdrawRequest struct {
	RedeemID        int     `json:"redeem_id" binding:"required"`
	BankAccount     string  `json:"bank_account" binding:"required"`
	BankName        *string `json:"bank_name"`
	BeneficiaryName *string `json:"beneficiary_name"`
	Amount          float64 `json:"amount" binding:"required"`
}

type WithdrawResponse struct {
	WithdrawID      int                `json:"withdraw_id"`
	Status          models.WithdrawStatus `json:"status"`
	Amount          float64            `json:"amount"`
	BankAccount     string             `json:"bank_account"`
	BankName        *string            `json:"bank_name"`
	BeneficiaryName *string            `json:"beneficiary_name"`
	CreatedAt       interface{}        `json:"created_at"`
}

func CreateWithdraw(c *gin.Context) {
	var req WithdrawRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var redeem models.Redeem
	if err := database.DB.First(&redeem, req.RedeemID).Error; err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "redeem not found"})
		return
	}

	if redeem.Status != models.RedeemConfirmed {
		c.JSON(http.StatusBadRequest, gin.H{"error": "redeem not confirmed yet"})
		return
	}

	withdraw := models.Withdraw{
		RedeemID:        redeem.ID,
		UserID:          redeem.UserID,
		Amount:          req.Amount,
		BankAccount:     req.BankAccount,
		BankName:        req.BankName,
		BeneficiaryName: req.BeneficiaryName,
		Status:          models.WithdrawPending,
		ProviderInfo:    models.JSONB{},
	}

	if err := database.DB.Create(&withdraw).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to create withdraw"})
		return
	}

	log := models.TransactionLog{
		Action:      "withdraw_requested",
		ReferenceID: &withdraw.ID,
		Detail: models.JSONB{
			"redeem_id":    redeem.ID,
			"amount":       req.Amount,
			"bank_account": req.BankAccount,
		},
	}
	database.DB.Create(&log)

	c.JSON(http.StatusOK, WithdrawResponse{
		WithdrawID:      withdraw.ID,
		Status:          withdraw.Status,
		Amount:          withdraw.Amount,
		BankAccount:     withdraw.BankAccount,
		BankName:        withdraw.BankName,
		BeneficiaryName: withdraw.BeneficiaryName,
		CreatedAt:       withdraw.CreatedAt,
	})
}

func GetWithdraw(c *gin.Context) {
	wid := c.Param("withdraw_id")

	var withdraw models.Withdraw
	if err := database.DB.First(&withdraw, wid).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "withdraw not found"})
		return
	}

	c.JSON(http.StatusOK, withdraw)
}

func ConfirmWithdraw(c *gin.Context) {
	withdrawID := c.Param("withdraw_id")

	var withdraw models.Withdraw
	if err := database.DB.First(&withdraw, withdrawID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "withdraw not found"})
		return
	}

	if withdraw.Status != models.WithdrawPending {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid status: " + string(withdraw.Status)})
		return
	}

	withdraw.Status = models.WithdrawConfirmed
	database.DB.Save(&withdraw)

	log := models.TransactionLog{
		Action:      "withdraw_confirmed",
		ReferenceID: &withdraw.ID,
		Detail: models.JSONB{
			"amount": withdraw.Amount,
		},
	}
	database.DB.Create(&log)

	c.JSON(http.StatusOK, gin.H{
		"withdraw_id": withdraw.ID,
		"status":      withdraw.Status,
	})
}
