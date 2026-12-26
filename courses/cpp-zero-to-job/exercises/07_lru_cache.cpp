#include <cassert>
#include <cstddef>
#include <iostream>
#include <list>
#include <unordered_map>
#include <utility>

class LRUCache {
public:
    explicit LRUCache(std::size_t capacity) : cap_{capacity} {}

    int get(int key) {
        auto it = map_.find(key);
        if (it == map_.end()) return -1;
        // O(1) 把命中的节点挪到链表头部（表示“最近刚刚用过”）
        items_.splice(items_.begin(), items_, it->second);
        return it->second->second;
    }

    void put(int key, int value) {
        if (cap_ == 0) return;
        if (auto it = map_.find(key); it != map_.end()) {
            it->second->second = value;
            items_.splice(items_.begin(), items_, it->second);
            return;
        }
        if (items_.size() == cap_) {
            // 容量满了，淘汰链表尾部最久未使用的元素
            int old_key = items_.back().first;
            map_.erase(old_key);
            items_.pop_back();
        }
        items_.emplace_front(key, value);
        map_[key] = items_.begin();
    }

private:
    using Node = std::pair<int, int>;
    std::size_t cap_;
    std::list<Node> items_; // 头部最新，尾部最旧
    std::unordered_map<int, std::list<Node>::iterator> map_;
};

int main() {
    LRUCache cache{2};
    cache.put(1, 10);
    cache.put(2, 20);
    assert(cache.get(1) == 10);  // 1 变成最新
    cache.put(3, 30);            // 淘汰 2！
    assert(cache.get(2) == -1);
    assert(cache.get(3) == 30);
    std::cout << "LRUCache tests passed!\n";
    return 0;
}
