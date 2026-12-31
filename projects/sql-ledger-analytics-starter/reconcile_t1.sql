WITH
ledger_bank AS (
    SELECT
        e.id AS entry_id,
        e.entry_date,
        date(e.entry_date, '+1 day') AS expected_bank_date,
        l.id AS line_id,
        l.reference AS external_ref,
        CASE l.direction
            WHEN 'D' THEN l.amount_cents
            ELSE -l.amount_cents
        END AS signed_cents,
        e.customer_id,
        e.description
    FROM journal_entries AS e
    JOIN journal_lines AS l ON l.entry_id = e.id
    JOIN accounts AS a ON a.id = l.account_id
    WHERE e.status = 'posted'
      AND a.code = '1002'
      AND l.reference IS NOT NULL
),
bank AS (
    SELECT
        id AS bank_line_id,
        booked_date,
        external_ref,
        CASE direction
            WHEN 'C' THEN amount_cents
            ELSE -amount_cents
        END AS signed_cents,
        memo
    FROM bank_statement_lines
)
SELECT
    'matched' AS result,
    l.external_ref,
    l.expected_bank_date,
    b.booked_date,
    l.signed_cents AS ledger_cents,
    b.signed_cents AS bank_cents
FROM ledger_bank AS l
JOIN bank AS b ON b.external_ref = l.external_ref
WHERE l.signed_cents = b.signed_cents
  AND b.booked_date = l.expected_bank_date

UNION ALL

SELECT
    'timing_exception',
    l.external_ref,
    l.expected_bank_date,
    b.booked_date,
    l.signed_cents,
    b.signed_cents
FROM ledger_bank AS l
JOIN bank AS b ON b.external_ref = l.external_ref
WHERE l.signed_cents = b.signed_cents
  AND b.booked_date <> l.expected_bank_date

UNION ALL

SELECT
    'amount_mismatch',
    l.external_ref,
    l.expected_bank_date,
    b.booked_date,
    l.signed_cents,
    b.signed_cents
FROM ledger_bank AS l
JOIN bank AS b ON b.external_ref = l.external_ref
WHERE l.signed_cents <> b.signed_cents

UNION ALL

SELECT
    'ledger_only',
    l.external_ref,
    l.expected_bank_date,
    NULL,
    l.signed_cents,
    NULL
FROM ledger_bank AS l
WHERE NOT EXISTS (
    SELECT 1 FROM bank AS b WHERE b.external_ref = l.external_ref
)

UNION ALL

SELECT
    'bank_only',
    b.external_ref,
    NULL,
    b.booked_date,
    NULL,
    b.signed_cents
FROM bank AS b
WHERE NOT EXISTS (
    SELECT 1 FROM ledger_bank AS l WHERE l.external_ref = b.external_ref
)

ORDER BY result, external_ref;
