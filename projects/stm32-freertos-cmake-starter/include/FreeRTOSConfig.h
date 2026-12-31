#ifndef FREERTOS_CONFIG_H
#define FREERTOS_CONFIG_H

/* 面向 Cortex-M4F + STM32F4 的最小参考 FreeRTOSConfig.h */
#include <stdint.h>

extern uint32_t SystemCoreClock;

#define configUSE_PREEMPTION                        1
#define configUSE_IDLE_HOOK                         0
#define configUSE_TICK_HOOK                         0
#define configCPU_CLOCK_HZ                          (SystemCoreClock)
#define configTICK_RATE_HZ                          ((TickType_t)1000)
#define configMAX_PRIORITIES                        (7)
#define configMINIMAL_STACK_SIZE                    ((uint16_t)128)
#define configTOTAL_HEAP_SIZE                       ((size_t)(24 * 1024))
#define configMAX_TASK_NAME_LEN                     (16)
#define configUSE_16_BIT_TICKS                      0
#define configUSE_MUTEXES                           1
#define configUSE_COUNTING_SEMAPHORES               1
#define configUSE_TASK_NOTIFICATIONS                1

/* 调试阶段必开：栈溢出检测模式 2 + 堆分配失败钩子 */
#define configCHECK_FOR_STACK_OVERFLOW              2
#define configUSE_MALLOC_FAILED_HOOK                1

/* Cortex-M4 4 位优先级（STM32 常见 0..15）：
 * 数值 >= 5 的中断允许调用 *FromISR API；0..4 严禁调用 FreeRTOS API！ */
#define configPRIO_BITS                             4
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY     15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5

#define configKERNEL_INTERRUPT_PRIORITY \
    (configLIBRARY_LOWEST_INTERRUPT_PRIORITY << (8 - configPRIO_BITS))
#define configMAX_SYSCALL_INTERRUPT_PRIORITY \
    (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS))

/* API 开关 */
#define INCLUDE_vTaskPrioritySet                    1
#define INCLUDE_uxTaskPriorityGet                   1
#define INCLUDE_vTaskDelete                         1
#define INCLUDE_vTaskDelay                          1
#define INCLUDE_vTaskDelayUntil                     1
#define INCLUDE_uxTaskGetStackHighWaterMark         1

/* 将 FreeRTOS 异常处理器映射到 CMSIS 标准符号 */
#define vPortSVCHandler     SVC_Handler
#define xPortPendSVHandler  PendSV_Handler
#define xPortSysTickHandler SysTick_Handler

#endif /* FREERTOS_CONFIG_H */
