# Media MCP Tools Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expose media browsing and retrieval as MCP tools so AI assistants can list and view images, videos, documents, and audio files from WhatsApp conversations.

**Architecture:** Add two new MCP tools (`list_media`, `get_media`) following the existing tool registration pattern in `mcp/tools.go` + `mcp/handlers.go`. Add a new storage query for combined chat+type filtering. Update the default auto-download config to include videos and documents.

**Tech Stack:** Go, mcp-go SDK (`NewToolResultImage`, `NewToolResultText`), SQLite

---

### Task 1: Add combined chat+type media query to storage layer

**Files:**
- Modify: `storage/media.go` (add new method after `GetMediaByChat` at line 320)

- [ ] **Step 1: Add `ListMedia` method to `MediaStore`**

This method combines the functionality of `GetMediaByChat` and `ListMediaByType` into one query with optional filters. Add this after the `GetMediaByChat` method (line 320) in `storage/media.go`:

```go
// ListMedia returns media filtered by optional chat JID and/or MIME type prefix.
// Both filters are optional — omit either by passing an empty string.
func (s *MediaStore) ListMedia(chatJID string, mimeTypePrefix string, limit int) ([]MediaMetadata, error) {
	var conditions []string
	var args []any

	if chatJID != "" {
		conditions = append(conditions, "msg.chat_jid = ?")
		args = append(args, chatJID)
	}
	if mimeTypePrefix != "" {
		conditions = append(conditions, "m.mime_type LIKE ?")
		args = append(args, mimeTypePrefix+"%")
	}

	where := ""
	if len(conditions) > 0 {
		where = "WHERE " + strings.Join(conditions, " AND ")
	}

	query := fmt.Sprintf(`
	SELECT m.message_id, m.file_path, m.file_name, m.file_size, m.mime_type,
	       m.width, m.height, m.duration, m.download_status, m.download_timestamp, m.download_error
	FROM media_metadata m
	JOIN messages msg ON m.message_id = msg.id
	%s
	ORDER BY msg.timestamp DESC
	LIMIT ?
	`, where)

	args = append(args, limit)

	rows, err := s.db.Query(query, args...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var results []MediaMetadata
	for rows.Next() {
		var meta MediaMetadata
		var filePath sql.NullString
		var width, height, duration sql.NullInt64
		var downloadTimestampUnix sql.NullInt64
		var downloadError sql.NullString

		err := rows.Scan(
			&meta.MessageID,
			&filePath,
			&meta.FileName,
			&meta.FileSize,
			&meta.MimeType,
			&width,
			&height,
			&duration,
			&meta.DownloadStatus,
			&downloadTimestampUnix,
			&downloadError,
		)
		if err != nil {
			return nil, err
		}

		if filePath.Valid {
			meta.FilePath = filePath.String
		}
		if width.Valid {
			w := int(width.Int64)
			meta.Width = &w
		}
		if height.Valid {
			h := int(height.Int64)
			meta.Height = &h
		}
		if duration.Valid {
			d := int(duration.Int64)
			meta.Duration = &d
		}
		if downloadTimestampUnix.Valid {
			ts := time.Unix(downloadTimestampUnix.Int64, 0)
			meta.DownloadTimestamp = &ts
		}
		if downloadError.Valid {
			meta.DownloadError = downloadError.String
		}

		results = append(results, meta)
	}

	return results, rows.Err()
}
```

- [ ] **Step 2: Add `strings` import**

The file already imports `"fmt"` and `"time"` but not `"strings"`. Add it to the import block at line 3-7:

```go
import (
	"database/sql"
	"fmt"
	"strings"
	"time"
)
```

- [ ] **Step 3: Verify it compiles**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 4: Commit**

```bash
git add storage/media.go
git commit -m "feat: add ListMedia query with combined chat+type filtering"
```

---

### Task 2: Add `list_media` MCP tool

**Files:**
- Modify: `mcp/tools.go` (add tool registration after `get_my_info` tool)
- Modify: `mcp/handlers.go` (add handler method)

- [ ] **Step 1: Register the `list_media` tool in `mcp/tools.go`**

Add after the `get_my_info` tool registration (after line 116, before the closing `}`):

```go
	// 8. list media files
	m.server.AddTool(
		mcp.NewTool("list_media",
			mcp.WithDescription("List media files (images, videos, audio, documents, stickers) from WhatsApp chats. Can filter by chat and/or media type. Returns metadata including filename, size, dimensions, and download status."),
			mcp.WithString("chat_jid",
				mcp.Description("filter by chat JID (optional - omit to search across all chats)"),
			),
			mcp.WithString("media_type",
				mcp.Description("filter by media type: 'image', 'video', 'audio', 'document', or 'sticker' (optional - omit for all types)"),
			),
			mcp.WithNumber("limit",
				mcp.Description("maximum number of results to return (default: 50, max: 200)"),
			),
		),
		m.handleListMedia,
	)
```

- [ ] **Step 2: Add the `handleListMedia` handler in `mcp/handlers.go`**

Add this method at the end of the file (after `handleGetMyInfo`):

```go
// handleListMedia handles the list_media tool request.
func (m *MCPServer) handleListMedia(ctx context.Context, request mcp.CallToolRequest) (*mcp.CallToolResult, error) {
	chatJID := request.GetString("chat_jid", "")
	mediaType := request.GetString("media_type", "")
	limit := request.GetFloat("limit", 50.0)
	if limit > 200 {
		limit = 200
	}

	// map media_type to MIME prefix
	var mimePrefix string
	switch mediaType {
	case "image":
		mimePrefix = "image/"
	case "video":
		mimePrefix = "video/"
	case "audio":
		mimePrefix = "audio/"
	case "document":
		mimePrefix = "application/"
	case "sticker":
		mimePrefix = "image/webp"
	case "":
		mimePrefix = ""
	default:
		return mcp.NewToolResultError(fmt.Sprintf("invalid media_type '%s': must be one of: image, video, audio, document, sticker", mediaType)), nil
	}

	media, err := m.mediaStore.ListMedia(chatJID, mimePrefix, int(limit))
	if err != nil {
		return mcp.NewToolResultError(fmt.Sprintf("failed to list media: %v", err)), nil
	}

	var result strings.Builder
	fmt.Fprintf(&result, "Found %d media files", len(media))
	if chatJID != "" {
		fmt.Fprintf(&result, " in chat %s", chatJID)
	}
	if mediaType != "" {
		fmt.Fprintf(&result, " (type: %s)", mediaType)
	}
	result.WriteString(":\n\n")

	for i, meta := range media {
		fmt.Fprintf(&result, "%d. %s\n", i+1, meta.FileName)
		fmt.Fprintf(&result, "   Message ID: %s\n", meta.MessageID)
		fmt.Fprintf(&result, "   Type: %s | Size: %s\n", meta.MimeType, formatFileSize(meta.FileSize))

		if dims := formatDimensions(meta.Width, meta.Height); dims != "" {
			fmt.Fprintf(&result, "   Dimensions: %s\n", dims)
		}
		if dur := formatDuration(meta.Duration); dur != "" {
			fmt.Fprintf(&result, "   Duration: %s\n", dur)
		}

		switch meta.DownloadStatus {
		case "downloaded":
			result.WriteString("   Status: Downloaded\n")
		case "pending":
			result.WriteString("   Status: Not downloaded\n")
		case "failed":
			fmt.Fprintf(&result, "   Status: Download failed (%s)\n", meta.DownloadError)
		case "expired":
			result.WriteString("   Status: Expired\n")
		case "skipped":
			result.WriteString("   Status: Skipped (auto-download disabled for this type)\n")
		}
		result.WriteString("\n")
	}

	return mcp.NewToolResultText(result.String()), nil
}
```

- [ ] **Step 3: Verify it compiles**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 4: Commit**

```bash
git add mcp/tools.go mcp/handlers.go
git commit -m "feat: add list_media MCP tool for browsing media files"
```

---

### Task 3: Add `get_media` MCP tool

**Files:**
- Modify: `mcp/tools.go` (add tool registration)
- Modify: `mcp/handlers.go` (add handler method, add imports)

- [ ] **Step 1: Register the `get_media` tool in `mcp/tools.go`**

Add after the `list_media` tool registration:

```go
	// 9. get media file content
	m.server.AddTool(
		mcp.NewTool("get_media",
			mcp.WithDescription("Get a media file's content by message ID. Returns the file as an embedded image/blob that AI assistants can view. The media must have been downloaded already (check download status via list_media)."),
			mcp.WithString("message_id",
				mcp.Required(),
				mcp.Description("message ID of the media to retrieve (from list_media or get_chat_messages)"),
			),
		),
		m.handleGetMedia,
	)
```

- [ ] **Step 2: Add imports to `mcp/handlers.go`**

Add `"encoding/base64"`, `"os"`, `"path/filepath"`, and `"whatsapp-mcp/paths"` to the import block. The current imports at the top of handlers.go are:

```go
import (
	"context"
	"encoding/base64"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"time"

	"whatsapp-mcp/paths"
	"whatsapp-mcp/storage"

	"github.com/mark3labs/mcp-go/mcp"
)
```

- [ ] **Step 3: Add the `handleGetMedia` handler in `mcp/handlers.go`**

Add this method after `handleListMedia`:

```go
// handleGetMedia handles the get_media tool request.
func (m *MCPServer) handleGetMedia(ctx context.Context, request mcp.CallToolRequest) (*mcp.CallToolResult, error) {
	messageID, err := request.RequireString("message_id")
	if err != nil {
		return mcp.NewToolResultError("message_id parameter is required"), nil
	}

	// get media metadata
	meta, err := m.mediaStore.GetMediaMetadata(messageID)
	if err != nil {
		return mcp.NewToolResultError(fmt.Sprintf("failed to get media metadata: %v", err)), nil
	}
	if meta == nil {
		return mcp.NewToolResultError(fmt.Sprintf("no media found for message ID: %s", messageID)), nil
	}

	// check download status
	if meta.DownloadStatus != "downloaded" {
		return mcp.NewToolResultError(fmt.Sprintf(
			"media not downloaded (status: %s). File: %s (%s, %s)",
			meta.DownloadStatus, meta.FileName, meta.MimeType, formatFileSize(meta.FileSize),
		)), nil
	}

	// sanitize and validate file path
	cleanPath := filepath.Clean(meta.FilePath)
	if strings.Contains(cleanPath, "..") {
		return mcp.NewToolResultError("invalid file path"), nil
	}

	fullPath := paths.GetMediaPath(cleanPath)

	// validate path is within media directory
	mediaDir, err := filepath.Abs(paths.DataMediaDir)
	if err != nil {
		return mcp.NewToolResultError("failed to resolve media directory"), nil
	}
	absPath, err := filepath.Abs(fullPath)
	if err != nil {
		return mcp.NewToolResultError("failed to resolve file path"), nil
	}
	if !strings.HasPrefix(absPath, mediaDir+string(filepath.Separator)) && absPath != mediaDir {
		return mcp.NewToolResultError("invalid file path: outside media directory"), nil
	}

	// read file
	fileData, err := os.ReadFile(absPath)
	if err != nil {
		return mcp.NewToolResultError(fmt.Sprintf("failed to read media file: %v", err)), nil
	}

	encodedData := base64.StdEncoding.EncodeToString(fileData)

	// build description text
	desc := fmt.Sprintf("%s (%s, %s)", meta.FileName, meta.MimeType, formatFileSize(meta.FileSize))
	if dims := formatDimensions(meta.Width, meta.Height); dims != "" {
		desc += fmt.Sprintf(", %s", dims)
	}
	if dur := formatDuration(meta.Duration); dur != "" {
		desc += fmt.Sprintf(", duration: %s", dur)
	}

	// return as image for visual types, or as resource for non-visual types
	if strings.HasPrefix(meta.MimeType, "image/") {
		return mcp.NewToolResultImage(desc, encodedData, meta.MimeType), nil
	}

	// for non-image types (audio, video, documents), return as embedded resource
	return mcp.NewToolResultResource(desc, mcp.BlobResourceContents{
		URI:      fmt.Sprintf("whatsapp://media/%s", messageID),
		MIMEType: meta.MimeType,
		Blob:     encodedData,
	}), nil
}
```

- [ ] **Step 4: Verify it compiles**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 5: Commit**

```bash
git add mcp/tools.go mcp/handlers.go
git commit -m "feat: add get_media MCP tool for retrieving media file content"
```

---

### Task 4: Update auto-download defaults to include video and document

**Files:**
- Modify: `whatsapp/config.go:28` (change default types)
- Modify: `whatsapp/config.go:23` (change default max size)

- [ ] **Step 1: Update default auto-download types and max size**

In `whatsapp/config.go`, change line 23 from:
```go
AutoDownloadMaxSize:     config.GetEnvInt64("MEDIA_AUTO_DOWNLOAD_MAX_SIZE_MB", 10) * 1024 * 1024,
```
to:
```go
AutoDownloadMaxSize:     config.GetEnvInt64("MEDIA_AUTO_DOWNLOAD_MAX_SIZE_MB", 25) * 1024 * 1024,
```

And change line 28 from:
```go
typesStr := config.GetEnv("MEDIA_AUTO_DOWNLOAD_TYPES", "image,audio,sticker")
```
to:
```go
typesStr := config.GetEnv("MEDIA_AUTO_DOWNLOAD_TYPES", "image,audio,sticker,video,document")
```

- [ ] **Step 2: Verify it compiles**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 3: Commit**

```bash
git add whatsapp/config.go
git commit -m "feat: auto-download videos and documents by default (25MB max)"
```

---

### Task 5: Update MCP server instructions to mention media tools

**Files:**
- Modify: `mcp/server.go:28-34` (update instructions string)

- [ ] **Step 1: Update MCP server instructions**

In `mcp/server.go`, change the `server.WithInstructions` string (lines 28-34) from:
```go
server.WithInstructions(`WhatsApp integration for messaging operations.

Key workflow: find_chat → get_chat_messages or send_message
Always get chat_jid from find_chat before other operations.
JIDs are WhatsApp identifiers (e.g., 5511999999999@s.whatsapp.net).

Use prompts for common workflows or resources for detailed guides.`),
```
to:
```go
server.WithInstructions(`WhatsApp integration for messaging and media operations.

Key workflow: find_chat → get_chat_messages or send_message
Media workflow: list_media → get_media (to view images/files)
Always get chat_jid from find_chat before other operations.
JIDs are WhatsApp identifiers (e.g., 5511999999999@s.whatsapp.net).

Use prompts for common workflows or resources for detailed guides.`),
```

- [ ] **Step 2: Verify it compiles**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 3: Commit**

```bash
git add mcp/server.go
git commit -m "docs: update MCP instructions with media tool workflow"
```

---

### Task 6: Final integration verification

- [ ] **Step 1: Full build**

Run: `go build ./...`
Expected: Clean build, no errors.

- [ ] **Step 2: Verify tool count**

Run: `grep -c 'mcp.NewTool(' mcp/tools.go`
Expected: `9` (7 existing + 2 new)

- [ ] **Step 3: Verify the binary starts**

Run: `go build -o whatsapp-mcp . && echo "Build successful"`
Expected: "Build successful"
