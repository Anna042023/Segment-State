-- R79 comparator specification for Segment-State.
-- This file is a future timing gate, not a reported R79 timing result.
-- Required engine for an admissible run: DuckDB 1.5.5, one thread,
-- alternating route order, equality checked before timing.

CREATE TABLE obs AS
SELECT p::BIGINT AS p,
       t::BIGINT AS t,
       (((p*17+t*13)%101)-50)::DOUBLE/11.0 AS v
FROM range(100) P(p), range(0,101,10) T(t);

CREATE TABLE seg_table AS
SELECT p,
       t AS seg_start,
       lead(t,1,101) OVER (PARTITION BY p ORDER BY t)::BIGINT AS seg_end,
       v
FROM obs;

-- Direct gap-fill baseline used by the canonical benchmark.
WITH parts AS (SELECT DISTINCT p FROM obs),
     buckets AS (
       SELECT p,b::BIGINT AS b
       FROM parts, range(7,93) R(b)
     ),
     filled AS (
       SELECT p,b,
              (SELECT v
               FROM obs o
               WHERE o.p=buckets.p AND o.t<=buckets.b
               ORDER BY t DESC LIMIT 1) AS v
       FROM buckets
     )
SELECT p,sum(v) AS s
FROM filled
GROUP BY p
ORDER BY p;

-- Generic segment-SQL comparator over the same maintained representation.
-- R79 does NOT report a timing for this route; it is included so a future
-- same-runtime gate can separate representation benefit from native fusion.
SELECT p,
       sum((least(seg_end,93)-greatest(seg_start,7))*v) AS s
FROM seg_table
WHERE seg_end>7 AND seg_start<93
GROUP BY p
ORDER BY p;
