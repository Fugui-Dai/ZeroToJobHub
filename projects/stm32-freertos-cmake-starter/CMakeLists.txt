cmake_minimum_required(VERSION 3.22)

project(stm32_freertos_starter C ASM)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

# 默认示例目标：STM32F407 / Cortex-M4F（切换 G0/G4/H7 时同步修改工具链与链接脚本）
set(MCU_FLAGS
    -mcpu=cortex-m4
    -mthumb
    -mfpu=fpv4-sp-d16
    -mfloat-abi=hard
)

set(LINKER_SCRIPT "${CMAKE_CURRENT_SOURCE_DIR}/linker/STM32_FLASH.ld")

# 将 CubeMX 生成的 startup_*.s / system_*.c 与 FreeRTOS 源码放入 third_party/ 后启用：
# set(FREERTOS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/third_party/FreeRTOS-Kernel")
# file(GLOB FREERTOS_SOURCES
#     "${FREERTOS_DIR}/*.c"
#     "${FREERTOS_DIR}/portable/MemMang/heap_4.c"
#     "${FREERTOS_DIR}/portable/GCC/ARM_CM4F/port.c"
# )

add_executable(${PROJECT_NAME}.elf
    src/main.c
    src/app_ringbuf.c
    # ${FREERTOS_SOURCES}
    # third_party/device/startup_stm32f407xx.s
    # third_party/device/system_stm32f4xx.c
)

target_include_directories(${PROJECT_NAME}.elf PRIVATE
    include
    src
    # ${FREERTOS_DIR}/include
    # ${FREERTOS_DIR}/portable/GCC/ARM_CM4F
)

target_compile_definitions(${PROJECT_NAME}.elf PRIVATE
    USE_HAL_DRIVER
    STM32F407xx
)

target_compile_options(${PROJECT_NAME}.elf PRIVATE
    ${MCU_FLAGS}
    -Og
    -g3
    -Wall
    -Wextra
    -Werror
    -Wshadow
    -ffunction-sections
    -fdata-sections
)

target_link_options(${PROJECT_NAME}.elf PRIVATE
    ${MCU_FLAGS}
    -T${LINKER_SCRIPT}
    -Wl,-Map=${PROJECT_BINARY_DIR}/${PROJECT_NAME}.map,--cref
    -Wl,--gc-sections
    -Wl,--print-memory-usage
    --specs=nano.specs
    --specs=nosys.specs
)

# 自动导出 .hex 与 .bin 供产线烧录器 / Bootloader IAP 使用
add_custom_command(TARGET ${PROJECT_NAME}.elf POST_BUILD
    COMMAND ${CMAKE_OBJCOPY} -O ihex $<TARGET_FILE:${PROJECT_NAME}.elf> ${PROJECT_BINARY_DIR}/${PROJECT_NAME}.hex
    COMMAND ${CMAKE_OBJCOPY} -O binary $<TARGET_FILE:${PROJECT_NAME}.elf> ${PROJECT_BINARY_DIR}/${PROJECT_NAME}.bin
    COMMAND ${CMAKE_SIZE} $<TARGET_FILE:${PROJECT_NAME}.elf>
    COMMENT "Generating HEX/BIN firmware images and printing section sizes"
)
