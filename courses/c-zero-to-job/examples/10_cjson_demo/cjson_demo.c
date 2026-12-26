#include <stdio.h>
#include <stdlib.h>
#include "cJSON.h"

int main(void) {
    const char *raw = "{\"sensor\":\"DHT22\",\"temp\":26.5,\"ok\":true}";
    cJSON *root = cJSON_Parse(raw);
    if (root == NULL) {
        printf("JSON 解析失败\n");
        return 1;
    }

    const cJSON *sensor = cJSON_GetObjectItemCaseSensitive(root, "sensor");
    const cJSON *temp   = cJSON_GetObjectItemCaseSensitive(root, "temp");
    if (cJSON_IsString(sensor) && sensor->valuestring != NULL && cJSON_IsNumber(temp)) {
        printf("传感器=%s, 温度=%.1f°C\n", sensor->valuestring, temp->valuedouble);
    }
    cJSON_Delete(root);

    cJSON *out = cJSON_CreateObject();
    if (out == NULL) {
        return 1;
    }
    cJSON_AddStringToObject(out, "device", "node-01");
    cJSON_AddNumberToObject(out, "battery", 87);
    char *printed = cJSON_PrintUnformatted(out);
    if (printed != NULL) {
        printf("发送：%s\n", printed);
        free(printed);
    }
    cJSON_Delete(out);
    return 0;
}
