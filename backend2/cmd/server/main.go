package main

import (
	"log"
	"stable-mvp-backend/internal/blockchain"
	"stable-mvp-backend/internal/config"
	"stable-mvp-backend/internal/database"
	"stable-mvp-backend/internal/handlers"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

func main() {
	cfg := config.Load()

	if err := database.Init(cfg); err != nil {
		log.Fatalf("Failed to initialize database: %v", err)
	}

	if err := blockchain.Init(cfg); err != nil {
		log.Fatalf("Failed to initialize blockchain client: %v", err)
	}

	r := gin.Default()

	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"http://localhost:5173", "http://127.0.0.1:5173", "http://172.31.20.172:5173", "http://10.0.15.6:5173", "*"},
		AllowMethods:     []string{"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"},
		AllowHeaders:     []string{"Origin", "Content-Type", "Accept", "Authorization"},
		AllowCredentials: true,
	}))

	r.POST("/deposit", handlers.CreateDeposit)
	r.POST("/mint/approve/:mint_id", handlers.ApproveMint)
	r.GET("/mints/:mint_id", handlers.GetMint)

	r.POST("/redeem", handlers.CreateRedeem)
	r.GET("/redeems/:redeem_id", handlers.GetRedeem)
	r.GET("/redeems", handlers.ListRedeems)
	r.POST("/redeem/approve/:redeem_id", handlers.ApproveRedeem)

	r.POST("/withdraw", handlers.CreateWithdraw)
	r.GET("/withdraws/:withdraw_id", handlers.GetWithdraw)
	r.POST("/withdraw/confirm/:withdraw_id", handlers.ConfirmWithdraw)

	r.POST("/webhook/bank_deposit", handlers.BankDepositWebhook)
	r.POST("/webhook/chain_tx", handlers.ChainTxWebhook)
	r.POST("/webhook/bank_transfer", handlers.BankTransferWebhook)

	log.Println("Server starting on :8000")
	if err := r.Run(":8000"); err != nil {
		log.Fatalf("Failed to start server: %v", err)
	}
}
