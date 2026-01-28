package db

import (
	"database/sql"
	"path/filepath"

	_ "github.com/mattn/go-sqlite3"
)

// DB — глобальный пул соединений с базой данных.
var DB *sql.DB

// Init открывает соединение с SQLite и создаёт таблицу users при необходимости.
func Init(dbFile string) error {
	dbPath, err := filepath.Abs(dbFile)
	if err != nil {
		return err
	}

	conn, err := sql.Open("sqlite3", dbPath)
	if err != nil {
		return err
	}

	if err = conn.Ping(); err != nil {
		_ = conn.Close()
		return err
	}

	const createTable = `
	CREATE TABLE IF NOT EXISTS users (
		id   INTEGER PRIMARY KEY AUTOINCREMENT,
		name TEXT NOT NULL
	);
	`

	if _, err := conn.Exec(createTable); err != nil {
		_ = conn.Close()
		return err
	}

	DB = conn
	return nil
}

// Close закрывает глобальное соединение с БД, если оно инициализировано.
func Close() error {
	if DB != nil {
		return DB.Close()
	}
	return nil
}

