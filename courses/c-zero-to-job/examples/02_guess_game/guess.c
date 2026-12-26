#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    srand((unsigned int)time(NULL));
    int target = rand() % 100 + 1;
    int guess = 0;
    int tries = 0;

    printf("我心里想了一个 1~100 的数字，来猜吧！\n");
    while (1) {
        printf("请输入猜测：");
        if (scanf("%d", &guess) != 1) {
            printf("请输入有效整数！\n");
            int ch;
            while ((ch = getchar()) != '\n' && ch != EOF) {}
            if (ch == EOF) {
                return 1;
            }
            continue;
        }
        tries++;
        if (guess > target) {
            printf("猜大了！\n");
        } else if (guess < target) {
            printf("猜小了！\n");
        } else {
            printf("恭喜猜对啦！一共用了 %d 次。\n", tries);
            break;
        }
    }
    return 0;
}
