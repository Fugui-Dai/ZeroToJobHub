#include <cassert>
#include <cstddef>
#include <cstring>
#include <iostream>
#include <utility>

class MyString {
public:
    // 1. 普通构造
    explicit MyString(const char* s = "")
        : len_{s ? std::strlen(s) : 0},
          data_{new char[len_ + 1]} {
        if (s && len_ > 0) std::memcpy(data_, s, len_);
        data_[len_] = '\0';
    }

    // 2. 析构函数（Rule of 5 第 1 项）
    ~MyString() { delete[] data_; }

    // 3. 拷贝构造函数：深拷贝（第 2 项）
    MyString(const MyString& other)
        : len_{other.len_},
          data_{new char[len_ + 1]} {
        std::memcpy(data_, other.data_, len_ + 1);
    }

    // 4. 移动构造函数：偷走指针，置空对方，务必标 noexcept！（第 3 项）
    MyString(MyString&& other) noexcept
        : len_{std::exchange(other.len_, 0)},
          data_{std::exchange(other.data_, nullptr)} {}

    // 5. 统一赋值运算符：copy-and-swap 惯用法（同时优雅搞定拷贝赋值和移动赋值！第 4、5 项）
    //    - 传入左值 -> 调用拷贝构造造出临时副本 other
    //    - 传入右值 -> 调用移动构造造出临时副本 other
    //    - 交换内部成员 -> 旧内存由 other 离开函数时自动释放，天然防自赋值、强异常安全！
    MyString& operator=(MyString other) noexcept {
        swap(other);
        return *this;
    }

    void swap(MyString& other) noexcept {
        std::swap(len_, other.len_);
        std::swap(data_, other.data_);
    }

    const char* c_str() const noexcept { return data_ ? data_ : ""; }
    std::size_t size() const noexcept { return len_; }

private:
    std::size_t len_{0};
    char* data_{nullptr};
};

int main() {
    MyString a{"hello"};
    MyString b{a};                  // 深拷贝
    MyString c{"world"};
    c = a;                          // copy-and-swap 拷贝赋值
    MyString d{std::move(b)};       // 移动构造（b 变为空安全态）
    MyString e;
    e = std::move(c);               // copy-and-swap 移动赋值

    assert(std::strcmp(a.c_str(), "hello") == 0);
    assert(std::strcmp(d.c_str(), "hello") == 0);
    assert(std::strcmp(e.c_str(), "hello") == 0);
    assert(b.size() == 0);
    std::cout << "MyString Rule-of-5 tests passed!\n";
    return 0;
}
