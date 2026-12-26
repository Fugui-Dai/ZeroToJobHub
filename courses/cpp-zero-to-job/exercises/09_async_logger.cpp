#include <chrono>
#include <condition_variable>
#include <cstddef>
#include <ctime>
#include <fstream>
#include <iostream>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <thread>
#include <utility>
#include <vector>

class AsyncLogger {
public:
    enum class Level { Debug, Info, Warn, Error };

    explicit AsyncLogger(const std::string& filepath, std::size_t flush_batch = 100)
        : out_{filepath, std::ios::app}, flush_batch_{flush_batch} {
        if (!out_) throw std::runtime_error("Cannot open log file: " + filepath);
        writer_ = std::thread([this]() { background_loop(); });
    }

    ~AsyncLogger() {
        {
            std::lock_guard<std::mutex> lock(mtx_);
            stop_ = true;
        }
        cv_.notify_one();
        if (writer_.joinable()) writer_.join();
        out_.flush();
    }

    AsyncLogger(const AsyncLogger&) = delete;
    AsyncLogger& operator=(const AsyncLogger&) = delete;

    void log(Level lv, std::string_view msg) {
        std::ostringstream line;
        line << utc_now() << " [" << level_str(lv) << "] " << msg << '\n';
        bool need_wake = false;
        {
            std::lock_guard<std::mutex> lock(mtx_);
            front_.push_back(line.str());
            need_wake = (front_.size() >= flush_batch_);
        }
        if (need_wake) cv_.notify_one();
    }

private:
    static const char* level_str(Level lv) noexcept {
        switch (lv) {
            case Level::Debug: return "DEBUG";
            case Level::Info:  return "INFO";
            case Level::Warn:  return "WARN";
            case Level::Error: return "ERROR";
        }
        return "INFO";
    }

    static std::string utc_now() {
        using namespace std::chrono;
        auto now = system_clock::now();
        std::time_t t = system_clock::to_time_t(now);
        std::tm utc_tm{};
#ifdef _WIN32
        gmtime_s(&utc_tm, &t);   // Windows MSVC 参数顺序
#else
        gmtime_r(&t, &utc_tm);   // macOS / Linux POSIX 参数顺序
#endif
        char buf[32]{};
        std::strftime(buf, sizeof(buf), "%Y-%m-%dT%H:%M:%SZ", &utc_tm);
        return buf;
    }

    void background_loop() {
        std::vector<std::string> back;
        back.reserve(flush_batch_);
        while (true) {
            {
                std::unique_lock<std::mutex> lock(mtx_);
                cv_.wait_for(lock, std::chrono::milliseconds(500),
                             [this]() { return stop_ || !front_.empty(); });
                if (stop_ && front_.empty()) break;
                front_.swap(back); // O(1) 指针交换！瞬间释放锁让业务线程继续跑
            }
            for (const auto& s : back) out_ << s;
            out_.flush();
            back.clear();
        }
    }

    std::ofstream out_;
    std::size_t flush_batch_;
    std::mutex mtx_;
    std::condition_variable cv_;
    std::vector<std::string> front_;
    std::thread writer_;
    bool stop_{false};
};

int main() {
    AsyncLogger logger{"async_demo.log"};
    for (int i = 0; i < 50; ++i) {
        logger.log(AsyncLogger::Level::Info, "Request handled #" + std::to_string(i));
    }
    logger.log(AsyncLogger::Level::Warn, "Demo warning line");
    std::cout << "AsyncLogger finished! Check async_demo.log\n";
    return 0;
}
