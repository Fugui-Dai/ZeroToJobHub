cmake_minimum_required(VERSION 3.20...4.0)
project(qt_worker_starter LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS Widgets)

add_executable(qt_worker_starter main.cpp)
target_link_libraries(qt_worker_starter PRIVATE Qt6::Widgets)
