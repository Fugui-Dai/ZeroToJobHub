#include <iostream>
#include <limits>
#include <random>

int main() {
    std::random_device rd;
    std::mt19937 gen{rd()};
    std::uniform_int_distribution<int> dist{1, 100};
    const int secret = dist(gen);
    const int max_tries = 7;

    int guess{};
    int attempts = 0;
    bool won = false;

    std::cout << "Guess the number (1-100), max " << max_tries << " attempts:\n";
    while (attempts < max_tries) {
        std::cout << "[" << (attempts + 1) << "/" << max_tries << "] > ";
        if (!(std::cin >> guess)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            std::cout << "Please enter an integer!\n";
            continue;
        }
        ++attempts;
        if (guess < 1 || guess > 100) {
            std::cout << "Out of range (1-100).\n";
            continue;
        }
        if (guess < secret) std::cout << "Too small!\n";
        else if (guess > secret) std::cout << "Too big!\n";
        else {
            std::cout << "Correct! Attempts: " << attempts << '\n';
            won = true;
            break;
        }
    }
    if (!won) std::cout << "Game over! The secret was " << secret << ".\n";
    return 0;
}
