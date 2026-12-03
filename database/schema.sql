
PRAGMA foreign_keys = ON;

-- 1. Events Table
CREATE TABLE IF NOT EXISTS Events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL,

    venue TEXT NOT NULL,

    start_at TEXT NOT NULL,

    capacity INTEGER NOT NULL
        CHECK (capacity > 0),

    vip_capacity INTEGER NOT NULL DEFAULT 0
        CHECK (
            vip_capacity >= 0
            AND vip_capacity * 10 <= capacity
        ),

    general_price_cents INTEGER NOT NULL
        CHECK (general_price_cents >= 0),

    vip_price_cents INTEGER NOT NULL
        CHECK (vip_price_cents >= 0)
);

-- 2. Attendees Table
CREATE TABLE IF NOT EXISTS Attendees (
    attendee_id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE COLLATE NOCASE,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. Tickets Table
CREATE TABLE IF NOT EXISTS Tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,

    event_id INTEGER NOT NULL,

    attendee_id INTEGER NOT NULL,

    ticket_code TEXT NOT NULL UNIQUE,

    ticket_type TEXT NOT NULL
        CHECK (ticket_type IN ('GENERAL', 'VIP')),

    status TEXT NOT NULL DEFAULT 'VALID'
        CHECK (status IN ('VALID', 'USED', 'CANCELLED')),

    base_price_cents INTEGER NOT NULL
        CHECK (base_price_cents >= 0),

    discount_percent INTEGER NOT NULL DEFAULT 0
        CHECK (discount_percent BETWEEN 0 AND 20),

    is_early_bird INTEGER NOT NULL DEFAULT 0
        CHECK (is_early_bird IN (0, 1)),

    final_price_cents INTEGER NOT NULL
        CHECK (
            final_price_cents =
            base_price_cents -
            (base_price_cents * discount_percent / 100)
        ),

    purchased_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    checked_in_at TEXT,

    cancelled_at TEXT,

    CHECK (
        is_early_bird = 1 OR discount_percent = 0
    ),

    FOREIGN KEY (event_id)
        REFERENCES Events(event_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (attendee_id)
        REFERENCES Attendees(attendee_id)
        ON DELETE RESTRICT
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_tickets_event
ON Tickets(event_id);

CREATE INDEX IF NOT EXISTS idx_tickets_attendee
ON Tickets(attendee_id);

CREATE INDEX IF NOT EXISTS idx_tickets_status
ON Tickets(status);
