package models

// User представляет собой сущность пользователя в системе.
type User struct {
	ID   int64  `json:"id"`
	Name string `json:"name"`
}

