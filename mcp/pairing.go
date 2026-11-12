package mcp

import (
	"context"
	"encoding/base64"
	"time"

	"github.com/mark3labs/mcp-go/mcp"
	"github.com/skip2/go-qrcode"
	"whatsapp-mcp/whatsapp"
)

func (m *MCPServer) registerPairingTool() {
	m.server.AddTool(
		mcp.NewTool("link_whatsapp",
			mcp.WithDescription("Link this WhatsApp connector to the user's phone. Shows a QR code to scan in WhatsApp → Settings → Linked devices → Link a device. Call again if the code expired (codes rotate about every 20 seconds). Says so when already linked."),
		),
		func(ctx context.Context, r mcp.CallToolRequest) (*mcp.CallToolResult, error) {
			if m.wa.IsLoggedIn() {
				return mcp.NewToolResultText("WhatsApp is linked and connected. Nothing to do."), nil
			}
			code, event, at := whatsapp.PairingState()
			if code == "" || event != "code" || time.Since(at) > 60*time.Second {
				return mcp.NewToolResultText("No fresh QR code yet (last event: " + event + "). Wait a few seconds and call link_whatsapp again. If it keeps failing, restart Claude."), nil
			}
			png, err := qrcode.Encode(code, qrcode.Medium, 512)
			if err != nil {
				return mcp.NewToolResultError("could not render QR code: " + err.Error()), nil
			}
			return mcp.NewToolResultImage(
				"Scan this with your phone: WhatsApp → Settings → Linked devices → Link a device. The code changes about every 20 seconds; if it fails, ask for a new one.",
				base64.StdEncoding.EncodeToString(png), "image/png"), nil
		},
	)
}
