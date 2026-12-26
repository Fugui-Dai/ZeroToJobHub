cmake_minimum_required(VERSION 3.16)
project(env_monitor LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_executable(env_monitor
    src/main.c
    src/crc16.c
    src/filter.c
    src/ringbuf.c
    src/ota.c
)
target_include_directories(env_monitor PRIVATE include)
target_compile_options(env_monitor PRIVATE -Wall -Wextra -Werror)
