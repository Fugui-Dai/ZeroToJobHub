CC     := gcc
CFLAGS := -std=c11 -Wall -Wextra -Werror -g
TARGET := contacts

$(TARGET): main.o contact.o
	$(CC) main.o contact.o -o $(TARGET)

main.o: main.c contact.h
	$(CC) $(CFLAGS) -c main.c

contact.o: contact.c contact.h
	$(CC) $(CFLAGS) -c contact.c

.PHONY: clean
clean:
	rm -f *.o $(TARGET) $(TARGET).exe
