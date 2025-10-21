package handlers

import (
	"net/http"
	"stable-mvp-backend/internal/blockchain"
	"stable-mvp-backend/internal/database"
	"stable-mvp-backend/internal/models"
	"time"

	"github.com/gin-gonic/gin"
)

type RedeemRequest struct {
	UserID      string  `json:"user_id" binding:"required"`
	FromAddress string  `json:"from_address" binding:"required"`
	BankAccount string  `json:"bank_account" binding:"required"`
	Amount      float64 `json:"amount" binding:"required"`
}

type RedeemApproveRequest struct {
	AdminID      string `json:"admin_id" binding:"required"`
	AdminAddress string `json:"admin_address" binding:"required"`
}

func CreateRedeem(c *gin.Context) {
	var req RedeemRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	redeem := models.Redeem{
		UserID:      req.UserID,
		FromAddress: req.FromAddress,
		BankAccount: req.BankAccount,
		Amount:      req.Amount,
		Status:      models.RedeemRequested,
	}

	if err := database.DB.Create(&redeem).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to create redeem"})
		return
	}

	log := models.TransactionLog{
		Action:      "redeem_request",
		ReferenceID: &redeem.ID,
		Detail: models.JSONB{
			"user_id": req.UserID,
			"amount":  req.Amount,
		},
	}
	database.DB.Create(&log)

	c.JSON(http.StatusOK, redeem)
}

func GetRedeem(c *gin.Context) {
	redeemID := c.Param("redeem_id")

	var redeem models.Redeem
	if err := database.DB.First(&redeem, redeemID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "redeem not found"})
		return
	}

	c.JSON(http.StatusOK, redeem)
}

func ListRedeems(c *gin.Context) {
	limit := 100
	if l := c.Query("limit"); l != "" {
		c.ShouldBindQuery(&limit)
	}

	var redeems []models.Redeem
	database.DB.Order("created_at DESC").Limit(limit).Find(&redeems)

	c.JSON(http.StatusOK, redeems)
}

func ApproveRedeem(c *gin.Context) {
	redeemID := c.Param("redeem_id")

	var req RedeemApproveRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var redeem models.Redeem
	if err := database.DB.First(&redeem, redeemID).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "redeem not found"})
		return
	}

	if redeem.Status != models.RedeemRequested {
		c.JSON(http.StatusBadRequest, gin.H{"error": "redeem not in requested state"})
		return
	}

	txHash, err := blockchain.GlobalClient.Burn(redeem.FromAddress, redeem.Amount)
	if err != nil {
		redeem.Status = models.RedeemFailed
		database.DB.Save(&redeem)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "burn failed: " + err.Error()})
		return
	}

	now := time.Now()
	redeem.TxHash = &txHash
	redeem.Status = models.RedeemSubmitted
	redeem.AdminID = &req.AdminID
	redeem.AdminAddress = &req.AdminAddress
	redeem.ApprovedAt = &now
	database.DB.Save(&redeem)

	log := models.TransactionLog{
		TxHash:      &txHash,
		Action:      "redeem_burn_submitted",
		ReferenceID: &redeem.ID,
		Detail: models.JSONB{
			"admin":  req.AdminID,
			"from":   redeem.FromAddress,
			"amount": redeem.Amount,
		},
	}
	database.DB.Create(&log)

	c.JSON(http.StatusOK, redeem)
}
