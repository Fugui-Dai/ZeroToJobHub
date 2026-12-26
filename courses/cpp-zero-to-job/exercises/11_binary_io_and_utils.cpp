#include <bitset>
#include <cassert>
#include <charconv>
#include <compare>
#include <csignal>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <regex>
#include <string_view>

struct Version {
    int major{}, minor{};
    auto operator<=>(const Version&) const = default;
};

volatile std::sig_atomic_t g_stop = 0;
void handle_sig(int) { g_stop = 1; }

int main() {
    std::signal(SIGINT, handle_sig);
#ifdef SIGTERM
    std::signal(SIGTERM, handle_sig);
#endif

    // 1. const pointer combinations
    int x = 1, y = 2;
    const int* p1 = &x;
    p1 = &y;
    int* const p2 = &x;
    *p2 = 9;
    const int* const p3 = &x;
    assert(*p1 == 2 && *p2 == 9 && *p3 == 9);

    // 2. Binary file I/O (fixed-width integer)
    const std::filesystem::path bin_path{"tmp_demo.bin"};
    const std::uint32_t magic = 0x12345678u;
    {
        std::ofstream bout(bin_path, std::ios::binary);
        assert(bout.is_open());
        bout.write(reinterpret_cast<const char*>(&magic), sizeof(magic));
    }
    std::uint32_t loaded = 0;
    {
        std::ifstream bin(bin_path, std::ios::binary);
        assert(bin.is_open());
        bin.read(reinterpret_cast<char*>(&loaded), sizeof(loaded));
    }
    std::filesystem::remove(bin_path);
    assert(loaded == magic);

    // 3. std::bitset
    std::bitset<8> flags{0b00001010};
    assert(flags.count() == 2 && flags.test(1) && flags.test(3));

    // 4. std::from_chars
    std::string_view sv{"12345"};
    int parsed = 0;
    auto [ptr, ec] = std::from_chars(sv.data(), sv.data() + sv.size(), parsed);
    assert(ec == std::errc{} && ptr == sv.data() + sv.size() && parsed == 12345);

    // 5. C++20 spaceship operator
    assert((Version{1, 2} < Version{1, 10}));

    // 6. <regex> basic usage
    static const std::regex email_like(R"(\w+@\w+\.\w+)");
    assert(std::regex_match("hi@test.com", email_like));
    assert(!std::regex_match("not-an-email", email_like));

    assert(g_stop == 0);
    std::cout << "All binary IO & utility checks passed!\n";
    return 0;
}
