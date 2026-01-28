package main

import (
	"log"
	"net/http"

	"go_server/db"
	"go_server/handlers"
)

const dbFile = "test.db"

func main() {
	if err := db.Init(dbFile); err != nil {
		log.Fatalf("failed to init database: %v", err)
	}
	defer db.Close()

	http.HandleFunc("/users", handlers.CreateUser)
	http.HandleFunc("/users/", handlers.GetUser)

	log.Println("Go server is running on http://127.0.0.1:8080")
	if err := http.ListenAndServe(":8080", nil); err != nil {
		log.Fatalf("server failed: %v", err)
	}
}

