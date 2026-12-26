cmake_minimum_required(VERSION 3.16)
project(contacts LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_executable(contacts main.c contact.c)
target_compile_options(contacts PRIVATE -Wall -Wextra -Werror)
