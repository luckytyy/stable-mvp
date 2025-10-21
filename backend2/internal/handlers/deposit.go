package handlers

import (
	"net/http"
	"stable-mvp-backend/internal/blockchain"
	"stable-mvp-backend/internal/database"
	"stable-mvp-backend/internal/models"

	"github.com/gin-gonic/gin"
)

type DepositRequest struct {
	UserID     string  `json:"user_id" binding:"required"`
	FiatAmount float64 `json:"fiat_amount" binding:"required"`
	ToAddress  string  `json:"to_address" binding:"required"`
}

type MintApproveRequest struct {
	AdminAddress string `json:"admin_address" binding:"required"`
}

func CreateDeposit(c *gin.Context) {
	var req DepositRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	deposit := models.Deposit{
		UserID:     req.UserID,
		FiatAmount: req.FiatAmount,
		Status:     models.DepositPending,
		ExtraInfo:  models.JSONB{"to_address": req.ToAddress},
	}

	if err := database.DB.Create(&deposit).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to create deposit"})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"deposit_id": deposit.ID,
		"status":     deposit.Status,
	})
}

func ApproveMint(c *gin.Context) {
	mintID := c.Param("mint_id")

	var mint models.Mint
	if err := database.DB.First(&mint, mintID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "mint record not found"})
		return
	}

	txHash, err := blockchain.GlobalClient.Mint(mint.ToAddress, mint.Amount)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
		return
	}

	mint.TxHash = &txHash
	mint.Status = models.MintSubmitted
	database.DB.Save(&mint)

	c.JSON(http.StatusOK, gin.H{
		"mint_id": mint.ID,
		"status":  mint.Status,
		"tx_hash": mint.TxHash,
	})
}

func GetMint(c *gin.Context) {
	mintID := c.Param("mint_id")

	var mint models.Mint
	if err := database.DB.First(&mint, mintID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "mint not found"})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"id":         mint.ID,
		"deposit_id": mint.DepositID,
		"to_address": mint.ToAddress,
		"amount":     mint.Amount,
		"status":     mint.Status,
		"tx_hash":    mint.TxHash,
	})
}
