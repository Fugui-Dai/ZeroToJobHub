#include <cstddef>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

namespace fs = std::filesystem;

struct TodoItem {
    std::string title;
    bool done{false};
};

void show_list(const std::vector<TodoItem>& items) {
    if (items.empty()) {
        std::cout << "(empty)\n";
        return;
    }
    for (std::size_t i = 0; i < items.size(); ++i) {
        std::cout << (i + 1) << ". " << (items[i].done ? "[x] " : "[ ] ")
                  << items[i].title << '\n';
    }
}

void save_todos(const fs::path& file, const std::vector<TodoItem>& items) {
    std::ofstream out(file);
    if (!out) {
        std::cerr << "Failed to write: " << file << '\n';
        return;
    }
    for (const auto& item : items) {
        out << (item.done ? '1' : '0') << '|' << item.title << '\n';
    }
}

std::vector<TodoItem> load_todos(const fs::path& file) {
    std::vector<TodoItem> items;
    if (!fs::exists(file)) return items;
    std::ifstream in(file);
    std::string line;
    while (std::getline(in, line)) {
        if (line.size() >= 2 && line[1] == '|') {
            items.push_back({line.substr(2), line[0] == '1'});
        }
    }
    return items;
}

int main() {
    const fs::path storage{"todos_data.txt"};
    auto items = load_todos(storage);
    std::cout << "Loaded " << items.size() << " item(s) from " << storage << '\n';

    while (true) {
        std::cout << "\n1) Add  2) List  3) Done  4) Delete  5) Save & Quit\n> ";
        int cmd{};
        if (!(std::cin >> cmd)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            std::cout << "Invalid input.\n";
            continue;
        }
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');

        if (cmd == 1) {
            std::cout << "Title: ";
            std::string title;
            std::getline(std::cin, title);
            if (!title.empty()) items.push_back({title, false});
        } else if (cmd == 2) {
            show_list(items);
        } else if (cmd == 3 || cmd == 4) {
            show_list(items);
            std::cout << "Item number: ";
            std::size_t idx{};
            if ((std::cin >> idx) && idx >= 1 && idx <= items.size()) {
                if (cmd == 3) items[idx - 1].done = true;
                else items.erase(items.begin() + static_cast<std::ptrdiff_t>(idx - 1));
            } else {
                std::cin.clear();
                std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
                std::cout << "Invalid number.\n";
            }
        } else if (cmd == 5) {
            save_todos(storage, items);
            std::cout << "Saved. Bye!\n";
            break;
        } else {
            std::cout << "Choose 1-5.\n";
        }
    }
    return 0;
}
