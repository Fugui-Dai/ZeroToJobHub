#include <stdint.h>
#include "app_ringbuf.h"

/*
 * STM32 + FreeRTOS + CMake 最小启动骨架（C11，零动态内存业务缓冲）
 * 将 third_party/FreeRTOS-Kernel 与 ST HAL 接入 CMakeLists.txt 后，
 * 取消下面 USE_FREERTOS 注释并接上实际硬件初始化（SystemClock_Config / MX_GPIO_Init）。
 */
static uint8_t s_rx_storage[256];
static app_ringbuf_t s_rx_rb;

#ifdef USE_FREERTOS
#include "FreeRTOS.h"
#include "task.h"

void vApplicationStackOverflowHook(TaskHandle_t xTask, char* pcTaskName) {
  (void)xTask;
  (void)pcTaskName;
  taskDISABLE_INTERRUPTS();
  for (;;) {
    /* 调试期可在此处打断点或通过 SEGGER RTT / 故障日志区记录任务名 */
  }
}

void vApplicationMallocFailedHook(void) {
  taskDISABLE_INTERRUPTS();
  for (;;) {
    /* configTOTAL_HEAP_SIZE 不足，排查大数组误放 FreeRTOS 堆 */
  }
}

static void heartbeat_task(void* arg) {
  (void)arg;
  TickType_t last_wake = xTaskGetTickCount();
  for (;;) {
    /* TODO: 替换为板级 LED 翻转，如 HAL_GPIO_TogglePin(LED_GPIO_Port, LED_Pin) */
    uint8_t byte = 0U;
    while (app_ringbuf_read(&s_rx_rb, &byte, 1U) == 1U) {
      /* TODO: 替换为协议帧解析（禁止在 ISR 里阻塞 printf！） */
      (void)byte;
    }
    vTaskDelayUntil(&last_wake, pdMS_TO_TICKS(500));
  }
}
#endif

void HardFault_Handler(void) {
  /* 量产取证：读取 SCB->CFSR / HFSR / BFAR / MMFAR 或接入 CmBacktrace */
  for (;;) {
  }
}

int main(void) {
  (void)app_ringbuf_init(&s_rx_rb, s_rx_storage, sizeof(s_rx_storage));

  /* TODO: HAL_Init(); SystemClock_Config(); MX_GPIO_Init(); MX_DMA_Init(); MX_USART1_UART_Init(); */

#ifdef USE_FREERTOS
  (void)xTaskCreate(heartbeat_task, "heartbeat", 256U, NULL, tskIDLE_PRIORITY + 2U, NULL);
  vTaskStartScheduler();
#endif

  for (;;) {
    /* 不应到达此处（若启动了调度器） */
  }
}
