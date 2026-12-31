PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    account_type TEXT NOT NULL CHECK (
        account_type IN ('asset', 'liability', 'equity', 'income', 'expense')
    ),
    normal_side TEXT NOT NULL CHECK (normal_side IN ('D', 'C'))
);

CREATE TABLE IF NOT EXISTS journal_entries (
    id INTEGER PRIMARY KEY,
    entry_date TEXT NOT NULL CHECK (date(entry_date) = entry_date),
    customer_id TEXT,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'posted')),
    posted_at TEXT
);

CREATE TABLE IF NOT EXISTS journal_lines (
    id INTEGER PRIMARY KEY,
    entry_id INTEGER NOT NULL
        REFERENCES journal_entries(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    direction TEXT NOT NULL CHECK (direction IN ('D', 'C')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    reference TEXT,
    memo TEXT
);

CREATE TABLE IF NOT EXISTS bank_statement_lines (
    id INTEGER PRIMARY KEY,
    booked_date TEXT NOT NULL CHECK (date(booked_date) = booked_date),
    external_ref TEXT NOT NULL UNIQUE,
    direction TEXT NOT NULL CHECK (direction IN ('D', 'C')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    memo TEXT
);

CREATE INDEX IF NOT EXISTS idx_entries_date
    ON journal_entries(entry_date, status);
CREATE INDEX IF NOT EXISTS idx_lines_entry
    ON journal_lines(entry_id);
CREATE INDEX IF NOT EXISTS idx_lines_reference
    ON journal_lines(reference);

CREATE TRIGGER IF NOT EXISTS trg_insert_draft_only
BEFORE INSERT ON journal_entries
WHEN NEW.status = 'posted'
BEGIN
    SELECT RAISE(ABORT, 'insert_as_draft_then_post');
END;

CREATE TRIGGER IF NOT EXISTS trg_balance_before_post
BEFORE UPDATE OF status ON journal_entries
WHEN OLD.status = 'draft' AND NEW.status = 'posted'
BEGIN
    SELECT RAISE(ABORT, 'journal_needs_two_lines')
    WHERE (
        SELECT COUNT(*) FROM journal_lines WHERE entry_id = NEW.id
    ) < 2;
    SELECT RAISE(ABORT, 'unbalanced journal')
    WHERE (
        SELECT COALESCE(
            SUM(CASE direction
                WHEN 'D' THEN amount_cents
                ELSE -amount_cents
            END),
            0
        )
        FROM journal_lines
        WHERE entry_id = NEW.id
    ) <> 0;
END;

CREATE TRIGGER IF NOT EXISTS trg_block_posted_line_insert
BEFORE INSERT ON journal_lines
WHEN (
    SELECT status FROM journal_entries WHERE id = NEW.entry_id
) = 'posted'
BEGIN
    SELECT RAISE(ABORT, 'posted_journal_immutable');
END;

CREATE TRIGGER IF NOT EXISTS trg_block_posted_line_update
BEFORE UPDATE ON journal_lines
WHEN (
    SELECT status FROM journal_entries WHERE id = OLD.entry_id
) = 'posted'
BEGIN
    SELECT RAISE(ABORT, 'posted_journal_immutable');
END;

CREATE TRIGGER IF NOT EXISTS trg_block_posted_line_delete
BEFORE DELETE ON journal_lines
WHEN (
    SELECT status FROM journal_entries WHERE id = OLD.entry_id
) = 'posted'
BEGIN
    SELECT RAISE(ABORT, 'posted_journal_immutable');
END;
