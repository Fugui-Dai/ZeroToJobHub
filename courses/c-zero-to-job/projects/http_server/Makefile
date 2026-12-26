CC      := gcc
CFLAGS  := -std=c11 -Wall -Wextra -Werror -O2 -Iinclude -pthread
LDFLAGS := -pthread
SRCS    := src/main.c src/http.c src/threadpool.c src/logger.c
OBJS    := $(SRCS:.c=.o)
TARGET  := mini_http

$(TARGET): $(OBJS)
	$(CC) $(OBJS) -o $@ $(LDFLAGS)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

asan: CFLAGS := -std=c11 -Wall -Wextra -Werror -g -O1 -Iinclude -pthread -fsanitize=address,undefined
asan: LDFLAGS := -pthread -fsanitize=address,undefined
asan: clean $(TARGET)

.PHONY: clean asan
clean:
	rm -f $(OBJS) $(TARGET)
