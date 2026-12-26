cmake_minimum_required(VERSION 3.20...4.0)
project(cpp_zero_to_job_exercises LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(ENABLE_ASAN "Enable AddressSanitizer and UndefinedBehaviorSanitizer (Debug)" OFF)
option(ENABLE_GTEST "Fetch GoogleTest and build unit test sample (requires network once)" OFF)
option(ENABLE_HTTP_STARTER "Build minimal POSIX HTTP static starter (Linux/macOS)" OFF)

find_package(Threads REQUIRED)
enable_testing()

function(configure_exercise target_name)
    if(MSVC)
        target_compile_options(${target_name} PRIVATE /W4 /utf-8 /EHsc)
        if(ENABLE_ASAN)
            target_compile_options(${target_name} PRIVATE /fsanitize=address)
        endif()
    else()
        target_compile_options(${target_name} PRIVATE -Wall -Wextra -Wpedantic)
        if(ENABLE_ASAN)
            target_compile_options(${target_name} PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer)
            target_link_options(${target_name} PRIVATE -fsanitize=address,undefined)
        endif()
    endif()
    target_link_libraries(${target_name} PRIVATE Threads::Threads)
endfunction()

# Interactive beginner demos (run manually in terminal)
foreach(demo 01_hello_utf8 02_calculator 03_guess_number 04_todo_persistent)
    add_executable(${demo} ${demo}.cpp)
    configure_exercise(${demo})
endforeach()

# Self-testing demos (verified automatically by ctest!)
foreach(test_bin
    05_mystring_rule5
    06_simple_shared_ptr
    07_lru_cache
    08_thread_pool
    09_async_logger
    10_spsc_ring_buffer
    11_binary_io_and_utils
)
    add_executable(${test_bin} ${test_bin}.cpp)
    configure_exercise(${test_bin})
    add_test(NAME ${test_bin} COMMAND ${test_bin})
endforeach()

# Optional smoke test for 01_hello_utf8
add_test(NAME 01_hello_utf8_runs COMMAND 01_hello_utf8)

# Optional SQLite demo (enabled automatically when SQLite3 dev headers are installed)
find_package(SQLite3 QUIET)
if(SQLite3_FOUND)
    add_executable(12_sqlite_demo 12_sqlite_demo.cpp)
    configure_exercise(12_sqlite_demo)
    target_link_libraries(12_sqlite_demo PRIVATE SQLite::SQLite3)
    add_test(NAME 12_sqlite_demo COMMAND 12_sqlite_demo)
    message(STATUS "SQLite3 found: enabling 12_sqlite_demo")
else()
    message(STATUS "SQLite3 not found: skipping 12_sqlite_demo (optional)")
endif()

# Platform-specific IO multiplexing demos
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
    add_executable(13_epoll_echo_linux 13_epoll_echo_linux.cpp)
    configure_exercise(13_epoll_echo_linux)
    message(STATUS "Linux detected: enabling 13_epoll_echo_linux")
elseif(APPLE)
    add_executable(14_kqueue_echo_macos 14_kqueue_echo_macos.cpp)
    configure_exercise(14_kqueue_echo_macos)
    message(STATUS "macOS detected: enabling 14_kqueue_echo_macos")
endif()

# Optional POSIX HTTP static server starter (Linux / macOS)
if(ENABLE_HTTP_STARTER AND UNIX)
    add_executable(http_static_server_posix starters/http_static_server_posix.cpp)
    configure_exercise(http_static_server_posix)
    message(STATUS "Enabling starters/http_static_server_posix")
endif()

# Optional GoogleTest unit-test sample (uses FetchContent; off by default for offline builds)
if(ENABLE_GTEST)
    include(FetchContent)
    set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
    FetchContent_Declare(
        googletest
        GIT_REPOSITORY https://github.com/google/googletest.git
        GIT_TAG        v1.18.0
    )
    FetchContent_MakeAvailable(googletest)
    add_executable(test_basics tests/test_basics.cpp)
    configure_exercise(test_basics)
    target_link_libraries(test_basics PRIVATE GTest::gtest_main)
    include(GoogleTest)
    gtest_discover_tests(test_basics)
    message(STATUS "GoogleTest enabled: building tests/test_basics.cpp")
endif()
