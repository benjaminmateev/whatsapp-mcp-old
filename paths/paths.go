package paths

import (
	"os"
	"path/filepath"
)

// DataDir is the base data directory. Defaults to ./data; set WHATSAPP_MCP_DATA_DIR to move it
// (the Claude Desktop extension points it at a folder in the user's home).
var DataDir = "./data"

// Storage paths for migrations and other persistent data.
const (
	MigrationsDir = "storage/migrations"
)

// Derived paths, recomputed by SetDataDir.
var (
	DataDBDir          string
	DataMediaDir       string
	MessagesDBPath     string
	WhatsAppAuthDBPath string
	WhatsAppLogPath    string
	QRCodePath         string
)

func init() {
	if d := os.Getenv("WHATSAPP_MCP_DATA_DIR"); d != "" {
		SetDataDir(d)
		return
	}
	SetDataDir(DataDir)
	QRCodePath = "./qr.png" // historical location for the default setup
}

// SetDataDir points every data path at dir.
func SetDataDir(dir string) {
	DataDir = dir
	DataDBDir = filepath.Join(dir, "db")
	DataMediaDir = filepath.Join(dir, "media")
	MessagesDBPath = filepath.Join(DataDBDir, "messages.db")
	WhatsAppAuthDBPath = filepath.Join(DataDBDir, "whatsapp_auth.db")
	WhatsAppLogPath = filepath.Join(dir, "whatsapp.log")
	QRCodePath = filepath.Join(dir, "qr.png")
}

// EnsureDataDirectories ensures that all required data directories exist.
func EnsureDataDirectories() error {
	for _, dir := range []string{DataDir, DataDBDir, DataMediaDir} {
		if err := os.MkdirAll(dir, 0755); err != nil {
			return err
		}
	}
	return nil
}

// GetMediaPath returns the full path for a media file given its relative path.
func GetMediaPath(relativePath string) string {
	return filepath.Join(DataMediaDir, relativePath)
}
