PRAGMA foreign_keys=ON;
CREATE TABLE campaign_records (
 record_id INTEGER PRIMARY KEY,
 age INTEGER NOT NULL CHECK(age>0),
 job TEXT NOT NULL, marital TEXT NOT NULL, education TEXT NOT NULL,
 "default" TEXT NOT NULL CHECK("default" IN ('yes','no')),
 balance INTEGER NOT NULL, housing TEXT NOT NULL CHECK(housing IN ('yes','no')),
 loan TEXT NOT NULL CHECK(loan IN ('yes','no')), contact TEXT NOT NULL,
 day INTEGER NOT NULL CHECK(day BETWEEN 1 AND 31), month TEXT NOT NULL,
 duration INTEGER NOT NULL CHECK(duration>=0),
 campaign INTEGER NOT NULL CHECK(campaign>=1),
 pdays INTEGER NOT NULL CHECK(pdays>=-1), previous INTEGER NOT NULL CHECK(previous>=0),
 poutcome TEXT NOT NULL, y TEXT NOT NULL CHECK(y IN ('yes','no'))
);
CREATE INDEX records_month ON campaign_records(month);
