---
order: 7
---
Trees keep keys in sorted order.
## B-trees
Balanced, sorted, good for range scans.
```sql
# this is a comment, not a heading
SELECT * FROM t WHERE k BETWEEN 1 AND 9;
```
## Hash index
Only equality lookups.
