package main

import (
	"math"
	"net/http"
	"strconv"
	"sync"
	"time"
)

type tokenBucket struct {
	mu      sync.Mutex
	rate    float64
	burst   float64
	tokens  float64
	updated time.Time
}

func newTokenBucket(rate float64, burst int) *tokenBucket {
	return &tokenBucket{
		rate:    rate,
		burst:   float64(burst),
		tokens:  float64(burst),
		updated: time.Now(),
	}
}

func (b *tokenBucket) allow(now time.Time) (bool, int, time.Duration) {
	b.mu.Lock()
	defer b.mu.Unlock()
	elapsed := now.Sub(b.updated).Seconds()
	b.tokens = math.Min(b.burst, b.tokens+elapsed*b.rate)
	b.updated = now
	if b.tokens >= 1 {
		b.tokens--
		return true, int(math.Floor(b.tokens)), 0
	}
	wait := time.Duration((1-b.tokens)/b.rate*float64(time.Second)) + time.Millisecond
	return false, 0, wait
}

func withRateLimit(next http.Handler, rate float64, burst int) http.Handler {
	bucket := newTokenBucket(rate, burst)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/healthz" {
			next.ServeHTTP(w, r)
			return
		}
		allowed, remaining, retryAfter := bucket.allow(time.Now())
		w.Header().Set("X-RateLimit-Limit", strconv.Itoa(burst))
		w.Header().Set("X-RateLimit-Remaining", strconv.Itoa(remaining))
		if !allowed {
			seconds := int(math.Ceil(retryAfter.Seconds()))
			w.Header().Set("Retry-After", strconv.Itoa(seconds))
			writeJSON(w, http.StatusTooManyRequests, map[string]string{
				"error": "rate_limited",
			})
			return
		}
		next.ServeHTTP(w, r)
	})
}
