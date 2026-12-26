#include <atomic>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <optional>
#include <thread>

// 单生产者 - 单消费者（SPSC）无锁队列：Cap 需 >= 2（留 1 格区分满与空）
template <typename T, std::size_t Cap>
class SpscRingBuffer {
    static_assert(Cap >= 2, "Capacity must be >= 2");
public:
    bool push(const T& item) {
        const auto tail = tail_.load(std::memory_order_relaxed);
        const auto next = (tail + 1) % Cap;
        if (next == head_.load(std::memory_order_acquire)) return false; // 满了
        buf_[tail] = item;
        // release 保证上面的 buf_[tail] 写入对消费者一定可见！
        tail_.store(next, std::memory_order_release);
        return true;
    }

    std::optional<T> pop() {
        const auto head = head_.load(std::memory_order_relaxed);
        if (head == tail_.load(std::memory_order_acquire)) return std::nullopt; // 空了
        T val = buf_[head];
        head_.store((head + 1) % Cap, std::memory_order_release);
        return val;
    }

private:
    T buf_[Cap]{};
    // alignas(64) 把生产者写指针和消费者读指针隔开到不同缓存行，防伪共享！
    alignas(64) std::atomic<std::size_t> head_{0};
    alignas(64) std::atomic<std::size_t> tail_{0};
};

int main() {
    SpscRingBuffer<int, 1024> rb;
    constexpr int N = 100'000;
    long long sum = 0;

    std::thread producer([&]() {
        for (int i = 1; i <= N; ++i) {
            while (!rb.push(i)) std::this_thread::yield();
        }
    });
    std::thread consumer([&]() {
        for (int i = 0; i < N; ++i) {
            std::optional<int> v;
            while (!(v = rb.pop()).has_value()) std::this_thread::yield();
            sum += *v;
        }
    });

    producer.join();
    consumer.join();
    assert(sum == 1LL * N * (N + 1) / 2);
    std::cout << "SpscRingBuffer passed! sum = " << sum << '\n';
    return 0;
}
