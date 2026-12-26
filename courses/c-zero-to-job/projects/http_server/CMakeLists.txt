cmake_minimum_required(VERSION 3.16)
project(mini_http LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

find_package(Threads REQUIRED)

add_executable(mini_http
    src/main.c
    src/http.c
    src/threadpool.c
    src/logger.c
)
target_include_directories(mini_http PRIVATE include)
target_compile_options(mini_http PRIVATE -Wall -Wextra -Werror)
target_link_libraries(mini_http PRIVATE Threads::Threads)
