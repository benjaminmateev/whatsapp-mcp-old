package whatsapp

import (
	"sync"
	"time"
)

// Pairing state, so the MCP layer can show the current QR code inside Claude.
var (
	pairMu     sync.Mutex
	pairCode   string
	pairEvent  string
	pairUpdate time.Time
)

// SetPairingState records the latest QR code or pairing event.
func SetPairingState(code, event string) {
	pairMu.Lock()
	defer pairMu.Unlock()
	if code != "" {
		pairCode = code
	}
	pairEvent = event
	pairUpdate = time.Now()
}

// PairingState returns the latest QR code (empty if none yet), the last event and when it changed.
func PairingState() (string, string, time.Time) {
	pairMu.Lock()
	defer pairMu.Unlock()
	return pairCode, pairEvent, pairUpdate
}
