#include <sqlite3.h>
#include <cassert>
#include <iostream>

int main() {
    sqlite3* db = nullptr;
    if (sqlite3_open(":memory:", &db) != SQLITE_OK) {
        std::cerr << "sqlite3_open failed\n";
        return 1;
    }

    const char* create_sql =
        "CREATE TABLE users(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL);";
    char* errmsg = nullptr;
    if (sqlite3_exec(db, create_sql, nullptr, nullptr, &errmsg) != SQLITE_OK) {
        std::cerr << "CREATE failed: " << (errmsg ? errmsg : "") << '\n';
        sqlite3_free(errmsg);
        sqlite3_close(db);
        return 1;
    }

    // Batch insert inside one transaction (orders of magnitude faster!)
    sqlite3_exec(db, "BEGIN;", nullptr, nullptr, nullptr);
    sqlite3_stmt* stmt = nullptr;
    const char* ins_sql = "INSERT INTO users(name) VALUES (?);";
    assert(sqlite3_prepare_v2(db, ins_sql, -1, &stmt, nullptr) == SQLITE_OK);

    const char* names[] = {"Alice", "Bob", "O'Brien"}; // O'Brien verifies SQL injection safety!
    for (const char* name : names) {
        sqlite3_reset(stmt);
        sqlite3_bind_text(stmt, 1, name, -1, SQLITE_TRANSIENT);
        assert(sqlite3_step(stmt) == SQLITE_DONE);
    }
    sqlite3_finalize(stmt);
    sqlite3_exec(db, "COMMIT;", nullptr, nullptr, nullptr);

    // Query back
    sqlite3_stmt* q = nullptr;
    assert(sqlite3_prepare_v2(db, "SELECT id, name FROM users ORDER BY id;", -1, &q, nullptr) == SQLITE_OK);
    int rows = 0;
    while (sqlite3_step(q) == SQLITE_ROW) {
        int id = sqlite3_column_int(q, 0);
        const unsigned char* text = sqlite3_column_text(q, 1);
        std::cout << id << ": " << (text ? reinterpret_cast<const char*>(text) : "") << '\n';
        ++rows;
    }
    sqlite3_finalize(q);
    sqlite3_close(db);
    assert(rows == 3);
    std::cout << "SQLite demo passed!\n";
    return 0;
}
