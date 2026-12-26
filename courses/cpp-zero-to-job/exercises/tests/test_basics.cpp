#include <gtest/gtest.h>

#include <cstddef>
#include <list>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

int binary_search_idx(const std::vector<int>& nums, int target) {
    int left = 0;
    int right = static_cast<int>(nums.size()) - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}

class BankAccount {
public:
    explicit BankAccount(double initial) : balance_{initial >= 0.0 ? initial : 0.0} {}
    bool deposit(double amount) {
        if (amount <= 0.0) return false;
        balance_ += amount;
        return true;
    }
    bool withdraw(double amount) {
        if (amount <= 0.0 || amount > balance_) return false;
        balance_ -= amount;
        return true;
    }
    double balance() const { return balance_; }

private:
    double balance_{0.0};
};

class MiniLRU {
public:
    explicit MiniLRU(std::size_t cap) : cap_{cap} {}
    int get(int key) {
        auto it = map_.find(key);
        if (it == map_.end()) return -1;
        items_.splice(items_.begin(), items_, it->second);
        return it->second->second;
    }
    void put(int key, int val) {
        if (cap_ == 0) return;
        if (auto it = map_.find(key); it != map_.end()) {
            it->second->second = val;
            items_.splice(items_.begin(), items_, it->second);
            return;
        }
        if (items_.size() == cap_) {
            map_.erase(items_.back().first);
            items_.pop_back();
        }
        items_.emplace_front(key, val);
        map_[key] = items_.begin();
    }

private:
    std::size_t cap_;
    std::list<std::pair<int, int>> items_;
    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> map_;
};

}  // namespace

TEST(BinarySearchTest, HandlesFoundMissingAndEmpty) {
    EXPECT_EQ(binary_search_idx({}, 5), -1);
    EXPECT_EQ(binary_search_idx({2, 5, 8, 12, 16}, 2), 0);
    EXPECT_EQ(binary_search_idx({2, 5, 8, 12, 16}, 16), 4);
    EXPECT_EQ(binary_search_idx({2, 5, 8, 12, 16}, 9), -1);
}

TEST(BankAccountTest, EnforcesBoundaryRules) {
    BankAccount negative_init{-50.0};
    EXPECT_DOUBLE_EQ(negative_init.balance(), 0.0);

    BankAccount acc{100.0};
    EXPECT_FALSE(acc.deposit(0.0));
    EXPECT_FALSE(acc.deposit(-10.0));
    EXPECT_TRUE(acc.deposit(50.0));
    EXPECT_FALSE(acc.withdraw(200.0));
    EXPECT_DOUBLE_EQ(acc.balance(), 150.0);
    EXPECT_TRUE(acc.withdraw(150.0));
    EXPECT_DOUBLE_EQ(acc.balance(), 0.0);
}

TEST(MiniLRUTest, EvictsLeastRecentlyUsed) {
    MiniLRU cache{2};
    cache.put(1, 10);
    cache.put(2, 20);
    EXPECT_EQ(cache.get(1), 10);
    cache.put(3, 30);
    EXPECT_EQ(cache.get(2), -1);
    EXPECT_EQ(cache.get(3), 30);
    cache.put(3, 300);
    EXPECT_EQ(cache.get(3), 300);
}
