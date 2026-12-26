#include <iostream>
#include <limits>

int main() {
    double a{};
    double b{};
    char op{};

    std::cout << "Enter expression (e.g. 3.5 * 2): ";
    if (!(std::cin >> a >> op >> b)) {
        std::cout << "Input error! Please enter: number operator number\n";
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        return 1;
    }

    if (op == '+') std::cout << a + b << '\n';
    else if (op == '-') std::cout << a - b << '\n';
    else if (op == '*') std::cout << a * b << '\n';
    else if (op == '/') {
        if (b == 0.0) std::cout << "Cannot divide by zero!\n";
        else std::cout << a / b << '\n';
    } else {
        std::cout << "Unknown operator: " << op << '\n';
    }
    return 0;
}
