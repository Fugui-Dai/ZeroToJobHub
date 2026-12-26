#include <atomic>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <utility>

template <typename T>
class SimpleSharedPtr {
public:
    explicit SimpleSharedPtr(T* raw = nullptr)
        : ptr_{raw},
          ref_count_{raw ? new std::atomic<std::size_t>{1} : nullptr} {}

    ~SimpleSharedPtr() { release(); }

    SimpleSharedPtr(const SimpleSharedPtr& other) noexcept
        : ptr_{other.ptr_}, ref_count_{other.ref_count_} {
        if (ref_count_) ref_count_->fetch_add(1, std::memory_order_relaxed);
    }

    SimpleSharedPtr(SimpleSharedPtr&& other) noexcept
        : ptr_{std::exchange(other.ptr_, nullptr)},
          ref_count_{std::exchange(other.ref_count_, nullptr)} {}

    SimpleSharedPtr& operator=(SimpleSharedPtr other) noexcept {
        swap(other);
        return *this;
    }

    void swap(SimpleSharedPtr& other) noexcept {
        std::swap(ptr_, other.ptr_);
        std::swap(ref_count_, other.ref_count_);
    }

    std::size_t use_count() const noexcept {
        return ref_count_ ? ref_count_->load(std::memory_order_acquire) : 0;
    }

    T* get() const noexcept { return ptr_; }
    T& operator*() const noexcept { return *ptr_; }
    T* operator->() const noexcept { return ptr_; }
    explicit operator bool() const noexcept { return ptr_ != nullptr; }

private:
    void release() noexcept {
        if (ref_count_ && ref_count_->fetch_sub(1, std::memory_order_acq_rel) == 1) {
            delete ptr_;
            delete ref_count_;
        }
        ptr_ = nullptr;
        ref_count_ = nullptr;
    }

    T* ptr_{nullptr};
    std::atomic<std::size_t>* ref_count_{nullptr};
};

struct Tracker {
    static inline int alive = 0;
    int id;
    explicit Tracker(int i) : id{i} { ++alive; }
    ~Tracker() { --alive; }
};

int main() {
    {
        SimpleSharedPtr<Tracker> p1{new Tracker{7}};
        assert(p1.use_count() == 1 && Tracker::alive == 1);
        {
            SimpleSharedPtr<Tracker> p2 = p1;
            assert(p1.use_count() == 2 && p2->id == 7);
            SimpleSharedPtr<Tracker> p3 = std::move(p2);
            assert(p1.use_count() == 2 && !p2 && p3.use_count() == 2);
        }
        assert(p1.use_count() == 1 && Tracker::alive == 1);
    }
    assert(Tracker::alive == 0);
    std::cout << "SimpleSharedPtr tests passed!\n";
    return 0;
}
