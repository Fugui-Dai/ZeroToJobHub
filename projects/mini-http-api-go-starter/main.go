package main

import (
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"strconv"
	"strings"
	"syscall"
	"time"
)

type config struct {
	addr           string
	ratePerSecond  float64
	burst          int
	requestTimeout time.Duration
	shutdownGrace  time.Duration
}

type api struct {
	logger *slog.Logger
}

type echoRequest struct {
	Message string `json:"message"`
}

type echoResponse struct {
	RequestID string `json:"request_id"`
	Message   string `json:"message"`
	Length    int    `json:"length"`
}

func main() {
	logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	cfg, err := loadConfig()
	if err != nil {
		logger.Error("invalid configuration", "error", err)
		os.Exit(2)
	}

	handler := newRoutes(logger)
	handler = withRateLimit(handler, cfg.ratePerSecond, cfg.burst)
	handler = http.TimeoutHandler(handler, cfg.requestTimeout, `{"error":"request_timeout"}`+"\n")
	handler = withRequestID(logger, handler)
	handler = withRecovery(logger, handler)

	server := &http.Server{
		Addr:              cfg.addr,
		Handler:           handler,
		ReadHeaderTimeout: 2 * time.Second,
		ReadTimeout:       5 * time.Second,
		WriteTimeout:      cfg.requestTimeout + 2*time.Second,
		IdleTimeout:       30 * time.Second,
	}

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt,
		syscall.SIGTERM,
	)
	defer stop()

	serverErr := make(chan error, 1)
	go func() {
		logger.Info(
			"server listening",
			"addr", cfg.addr,
			"rate_per_second", cfg.ratePerSecond,
			"burst", cfg.burst,
			"request_timeout", cfg.requestTimeout.String(),
		)
		serverErr <- server.ListenAndServe()
	}()

	select {
	case <-ctx.Done():
		logger.Info("shutdown signal received")
		shutdownCtx, cancel := context.WithTimeout(
			context.Background(),
			cfg.shutdownGrace,
		)
		defer cancel()
		if err := server.Shutdown(shutdownCtx); err != nil {
			_ = server.Close()
			logger.Error("graceful shutdown failed", "error", err)
			os.Exit(1)
		}
		logger.Info("graceful shutdown complete")
	case err := <-serverErr:
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			logger.Error("server stopped unexpectedly", "error", err)
			os.Exit(1)
		}
	}
}

func newRoutes(logger *slog.Logger) http.Handler {
	a := &api{logger: logger}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", a.health)
	mux.HandleFunc("POST /v1/echo", a.echo)
	mux.HandleFunc("GET /v1/slow", a.slow)
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "not_found"})
	})
	return mux
}

func (a *api) health(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]string{
		"status":  "ok",
		"service": "mini-http-api-go-starter",
	})
}

func (a *api) echo(w http.ResponseWriter, r *http.Request) {
	r.Body = http.MaxBytesReader(w, r.Body, 4<<10)
	decoder := json.NewDecoder(r.Body)
	decoder.DisallowUnknownFields()
	var input echoRequest
	if err := decoder.Decode(&input); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid_json"})
		return
	}
	if err := ensureEOF(decoder); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "invalid_json"})
		return
	}
	input.Message = strings.TrimSpace(input.Message)
	if input.Message == "" || len([]rune(input.Message)) > 500 {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]string{
			"error": "message_must_be_1_to_500_characters",
		})
		return
	}
	writeJSON(w, http.StatusOK, echoResponse{
		RequestID: requestIDFrom(r.Context()),
		Message:   input.Message,
		Length:    len([]rune(input.Message)),
	})
}

func (a *api) slow(w http.ResponseWriter, r *http.Request) {
	delay, err := time.ParseDuration(strings.TrimSpace(r.URL.Query().Get("wait")))
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{
			"error": "wait_must_be_go_duration",
		})
		return
	}
	if delay < 0 || delay > 10*time.Second {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]string{
			"error": "wait_must_be_between_0s_and_10s",
		})
		return
	}
	timer := time.NewTimer(delay)
	defer timer.Stop()
	select {
	case <-r.Context().Done():
		writeJSON(w, http.StatusServiceUnavailable, map[string]string{
			"error": "request_cancelled",
		})
	case <-timer.C:
		writeJSON(w, http.StatusOK, map[string]string{
			"status":     "finished",
			"request_id": requestIDFrom(r.Context()),
		})
	}
}

func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(value)
}

func ensureEOF(decoder *json.Decoder) error {
	var extra any
	err := decoder.Decode(&extra)
	if errors.Is(err, io.EOF) {
		return nil
	}
	if err == nil {
		return errors.New("multiple JSON values")
	}
	return err
}

func loadConfig() (config, error) {
	cfg := config{
		addr:           envString("ADDR", "127.0.0.1:8080"),
		ratePerSecond:  5,
		burst:          10,
		requestTimeout: 2 * time.Second,
		shutdownGrace:  5 * time.Second,
	}
	var err error
	cfg.ratePerSecond, err = envFloat("RATE_PER_SECOND", cfg.ratePerSecond)
	if err != nil || cfg.ratePerSecond <= 0 {
		return cfg, fmt.Errorf("RATE_PER_SECOND must be > 0")
	}
	cfg.burst, err = envInt("RATE_BURST", cfg.burst)
	if err != nil || cfg.burst < 1 {
		return cfg, fmt.Errorf("RATE_BURST must be >= 1")
	}
	cfg.requestTimeout, err = envDuration("REQUEST_TIMEOUT", cfg.requestTimeout)
	if err != nil || cfg.requestTimeout <= 0 {
		return cfg, fmt.Errorf("REQUEST_TIMEOUT must be > 0")
	}
	cfg.shutdownGrace, err = envDuration("SHUTDOWN_GRACE", cfg.shutdownGrace)
	if err != nil || cfg.shutdownGrace <= 0 {
		return cfg, fmt.Errorf("SHUTDOWN_GRACE must be > 0")
	}
	return cfg, nil
}

func envString(key, fallback string) string {
	if value := strings.TrimSpace(os.Getenv(key)); value != "" {
		return value
	}
	return fallback
}

func envFloat(key string, fallback float64) (float64, error) {
	raw := strings.TrimSpace(os.Getenv(key))
	if raw == "" {
		return fallback, nil
	}
	return strconv.ParseFloat(raw, 64)
}

func envInt(key string, fallback int) (int, error) {
	raw := strings.TrimSpace(os.Getenv(key))
	if raw == "" {
		return fallback, nil
	}
	return strconv.Atoi(raw)
}

func envDuration(key string, fallback time.Duration) (time.Duration, error) {
	raw := strings.TrimSpace(os.Getenv(key))
	if raw == "" {
		return fallback, nil
	}
	return time.ParseDuration(raw)
}

type requestIDKey struct{}

func withRequestID(logger *slog.Logger, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		id := newRequestID()
		ctx := context.WithValue(r.Context(), requestIDKey{}, id)
		w.Header().Set("X-Request-ID", id)
		recorder := &statusRecorder{ResponseWriter: w, status: http.StatusOK}
		started := time.Now()
		next.ServeHTTP(recorder, r.WithContext(ctx))
		logger.Info(
			"request",
			"request_id", id,
			"method", r.Method,
			"path", r.URL.Path,
			"status", recorder.status,
			"bytes", recorder.bytes,
			"duration_ms", time.Since(started).Milliseconds(),
		)
	})
}

func requestIDFrom(ctx context.Context) string {
	value, _ := ctx.Value(requestIDKey{}).(string)
	return value
}

func newRequestID() string {
	var raw [12]byte
	if _, err := rand.Read(raw[:]); err == nil {
		return hex.EncodeToString(raw[:])
	}
	return strconv.FormatInt(time.Now().UnixNano(), 36)
}

type statusRecorder struct {
	http.ResponseWriter
	status int
	bytes  int
}

func (r *statusRecorder) WriteHeader(status int) {
	r.status = status
	r.ResponseWriter.WriteHeader(status)
}

func (r *statusRecorder) Write(body []byte) (int, error) {
	n, err := r.ResponseWriter.Write(body)
	r.bytes += n
	return n, err
}

func (r *statusRecorder) Unwrap() http.ResponseWriter {
	return r.ResponseWriter
}

func withRecovery(logger *slog.Logger, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if recovered := recover(); recovered != nil {
				logger.Error(
					"panic recovered",
					"request_id", requestIDFrom(r.Context()),
					"value", fmt.Sprint(recovered),
				)
				writeJSON(w, http.StatusInternalServerError, map[string]string{
					"error": "internal_server_error",
				})
			}
		}()
		next.ServeHTTP(w, r)
	})
}
