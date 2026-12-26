CC      := gcc
CFLAGS  := -std=c11 -Wall -Wextra -Werror -g -Iinclude
SRCS    := src/main.c src/crc16.c src/filter.c src/ringbuf.c src/ota.c
OBJS    := $(SRCS:.c=.o)
TARGET  := env_monitor

$(TARGET): $(OBJS)
	$(CC) $(OBJS) -o $@

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

.PHONY: clean
clean:
	rm -f $(OBJS) $(TARGET) $(TARGET).exe
