# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

> **Synthetic teaching dataset.** Blinkit is used only as the scenario. All figures in this repository are generated data and are not real company performance.

## Setup and reproduction

- Python: Python 3.9 or newer (the generator and analysis use only the standard library).
- MySQL: MySQL Community Server 8.0 or later (CTEs and window functions are required).
- Run order: `python3 generate_data.py` (creates `load_data.sql`); execute `schema.sql` in MySQL; execute `load_data.sql` in the same selected `blinkit_ops` session; execute the labelled statements in `queries.sql`; run `python3 analysis.py`.
- The generated load file is committed unchanged after generation.

Generator self-check output:

```text
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}
```

| Self-check measure | Result |
|---|---:|
| clusters rows | 8 |
| dark_stores rows | 17 |
| categories rows | 6 |
| orders rows | 4,947 |
| SUM(delivery_minutes) | 45,822 |
| SUM(order_value_inr) | 1,826,582 |

## Part A

### A3 — row counts and sums

| Query | Result |
|---|---:|
| `SELECT COUNT(*) FROM clusters` | 8 |
| `SELECT COUNT(*) FROM dark_stores` | 17 |
| `SELECT COUNT(*) FROM categories` | 6 |
| `SELECT COUNT(*) FROM orders` | 4,947 |
| `SUM(delivery_minutes)` | 45,822 |
| `SUM(order_value_inr)` | 1,826,582 |

### A4a — orders whose store does not exist

| orphan_orders |
|---:|
| 0 |

### A4b — order count by store using COUNT(orders.order_id)

| store_id | store_name | order_count |
|---|---|---|
| 1 | Andheri West DS-1 | 339 |
| 2 | Bandra West DS-2 | 413 |
| 3 | Colaba DS-3 | 284 |
| 4 | Worli DS-4 | 331 |
| 5 | Vashi DS-5 | 322 |
| 6 | Nerul DS-6 | 267 |
| 7 | Thane West DS-7 | 241 |
| 8 | Mulund DS-8 | 206 |
| 9 | Koramangala DS-9 | 421 |
| 10 | HSR Layout DS-10 | 352 |
| 11 | Whitefield DS-11 | 337 |
| 12 | Marathahalli DS-12 | 309 |
| 13 | Indiranagar DS-13 | 378 |
| 14 | MG Road DS-14 | 308 |
| 15 | Electronic City DS-15 | 242 |
| 16 | Bannerghatta DS-16 | 197 |
| 17 | Thane East Pilot DS-17 | 0 |


Zero-order store: **store 17, Thane East Pilot DS-17**.

### A4c — same LEFT JOIN using COUNT(*)

| store_id | store_name | joined_row_count |
|---|---|---|
| 1 | Andheri West DS-1 | 339 |
| 2 | Bandra West DS-2 | 413 |
| 3 | Colaba DS-3 | 284 |
| 4 | Worli DS-4 | 331 |
| 5 | Vashi DS-5 | 322 |
| 6 | Nerul DS-6 | 267 |
| 7 | Thane West DS-7 | 241 |
| 8 | Mulund DS-8 | 206 |
| 9 | Koramangala DS-9 | 421 |
| 10 | HSR Layout DS-10 | 352 |
| 11 | Whitefield DS-11 | 337 |
| 12 | Marathahalli DS-12 | 309 |
| 13 | Indiranagar DS-13 | 378 |
| 14 | MG Road DS-14 | 308 |
| 15 | Electronic City DS-15 | 242 |
| 16 | Bannerghatta DS-16 | 197 |
| 17 | Thane East Pilot DS-17 | 1 |


`COUNT(*)` counts the preserved left-side store row even when the right-side `orders` columns are NULL, so the zero-order store receives a joined-row count of 1. `COUNT(orders.order_id)` ignores NULL values and therefore correctly returns 0 orders for that store.

### A5 — transaction and rollback demonstration

Statements run in this order:

```sql
START TRANSACTION;
SELECT COUNT(*) FROM orders WHERE store_id = 16 AND order_week = 8;
DELETE FROM orders WHERE store_id = 16 AND order_week = 8;
SELECT COUNT(*) FROM orders;
ROLLBACK;
SELECT COUNT(*) FROM orders;
```

| Check | Count |
|---|---:|
| Store 16, week 8, before delete | 33 |
| Total after delete | 4914 |
| Total after ROLLBACK | 4947 |

The delete is restricted to the indexed `store_id` and week-8 condition; rollback restores all rows. (Run these statements in MySQL Workbench to capture the transaction demonstration in your own session.)

## Part B output

The following is the complete output of `python3 analysis.py`:

```text
DAY PART BOUNDARIES
6: Morning
10: Morning
11: Afternoon
15: Afternoon
16: Evening
20: Evening
21: Late night
23: Late night
stored_day_part_mismatches: 0

STORE LOOKUPS AND UNORDERED STORES
zero_order_store: 17 | Thane East Pilot DS-17
total_orders: 4947

ALL-ORDER STATISTICS
all_orders_stats: (4947, 76.6525166767738, 9.262583383869012, 2.0826807152961706, 9)
computed_flag_disagreements: 0

BY HOUR
segment | orders | compliance_pct | mean_delivery | std_dev | mode
6 | 61 | 77.0 | 8.95 | 1.79 | 9
7 | 116 | 86.2 | 8.84 | 1.60 | 10
8 | 291 | 77.0 | 9.27 | 2.02 | 9
9 | 391 | 73.9 | 9.32 | 2.19 | 9
10 | 222 | 76.6 | 9.35 | 2.04 | 9
11 | 239 | 80.3 | 9.03 | 1.88 | 9
12 | 320 | 79.7 | 9.09 | 1.91 | 8
13 | 363 | 77.7 | 9.08 | 2.02 | 9
14 | 226 | 84.1 | 9.05 | 1.88 | 9
15 | 190 | 81.6 | 9.14 | 1.65 | 9
16 | 255 | 75.3 | 9.45 | 2.37 | 10
17 | 273 | 74.7 | 9.49 | 2.35 | 8
18 | 428 | 72.9 | 9.41 | 2.23 | 9
19 | 559 | 73.2 | 9.43 | 2.25 | 9
20 | 446 | 74.7 | 9.39 | 2.22 | 8
21 | 306 | 75.8 | 9.23 | 1.84 | 9
22 | 170 | 82.9 | 8.99 | 1.77 | 9
23 | 91 | 71.4 | 9.30 | 1.95 | 9
eligible_hour_lowest_compliance: hour 18 | 72.9%
eligible_hour_highest_compliance: hour 7 | 86.2%

BY CLUSTER
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Andheri-Bandra West | 752 | 52.5 | 10.63 | 2.62 | 10
Electronic City-Bannerghatta | 439 | 80.0 | 9.21 | 1.59 | 9
Indiranagar-CBD | 686 | 89.9 | 8.46 | 1.64 | 9
Koramangala-HSR | 773 | 78.3 | 9.13 | 2.01 | 8
Navi Mumbai | 589 | 82.9 | 9.01 | 1.60 | 9
South Mumbai | 615 | 92.0 | 8.27 | 1.62 | 8
Thane-Mulund | 447 | 75.2 | 9.32 | 1.90 | 9
Whitefield-Marathahalli | 646 | 67.2 | 9.85 | 2.08 | 9

BY CATEGORY
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Dairy and Eggs | 923 | 77.4 | 9.24 | 2.03 | 9
Fresh Produce | 1158 | 73.1 | 9.41 | 2.21 | 9
Home and Cleaning | 552 | 77.0 | 9.36 | 2.08 | 9
Personal Care | 523 | 80.7 | 9.10 | 2.01 | 9
Snacks and Beverages | 1012 | 78.3 | 9.11 | 2.09 | 9
Staples and Grains | 779 | 76.0 | 9.31 | 1.96 | 9

BY DAY PART
segment | orders | compliance_pct | mean_delivery | std_dev | mode
Afternoon | 1338 | 80.3 | 9.08 | 1.90 | 9
Evening | 1961 | 73.9 | 9.43 | 2.27 | 9
Late night | 567 | 77.2 | 9.17 | 1.84 | 9
Morning | 1081 | 76.8 | 9.24 | 2.04 | 9

ALL 32 CLUSTER-DAY-PART CELLS
cluster | day_part | orders | compliance_pct | mean_delivery | std_dev | mode
Andheri-Bandra West | Afternoon | 205 | 82.0 | 9.12 | 1.68 | 10
Andheri-Bandra West | Evening | 294 | 9.2 | 13.04 | 1.83 | 13
Andheri-Bandra West | Late night | 87 | 79.3 | 9.14 | 1.72 | 9
Andheri-Bandra West | Morning | 166 | 78.9 | 9.00 | 1.77 | 9
Electronic City-Bannerghatta | Afternoon | 125 | 76.0 | 9.34 | 1.63 | 9
Electronic City-Bannerghatta | Evening | 181 | 81.8 | 9.10 | 1.58 | 9
Electronic City-Bannerghatta | Late night | 54 | 79.6 | 9.24 | 1.43 | 9
Electronic City-Bannerghatta | Morning | 79 | 82.3 | 9.22 | 1.65 | 10
Indiranagar-CBD | Afternoon | 177 | 91.0 | 8.55 | 1.62 | 9
Indiranagar-CBD | Evening | 271 | 89.7 | 8.45 | 1.66 | 8
Indiranagar-CBD | Late night | 82 | 84.1 | 8.61 | 1.77 | 8
Indiranagar-CBD | Morning | 156 | 92.3 | 8.29 | 1.54 | 8
Koramangala-HSR | Afternoon | 214 | 59.8 | 9.99 | 2.58 | 8
Koramangala-HSR | Evening | 293 | 83.6 | 8.78 | 1.73 | 8
Koramangala-HSR | Late night | 94 | 85.1 | 8.94 | 1.43 | 8
Koramangala-HSR | Morning | 172 | 88.4 | 8.79 | 1.53 | 9
Navi Mumbai | Afternoon | 158 | 80.4 | 9.17 | 1.61 | 8
Navi Mumbai | Evening | 238 | 82.8 | 8.96 | 1.60 | 9
Navi Mumbai | Late night | 71 | 85.9 | 8.72 | 1.65 | 9
Navi Mumbai | Morning | 122 | 84.4 | 9.07 | 1.50 | 9
South Mumbai | Afternoon | 174 | 94.8 | 8.10 | 1.60 | 8
South Mumbai | Evening | 260 | 91.9 | 8.26 | 1.59 | 8
South Mumbai | Late night | 56 | 91.1 | 8.45 | 1.55 | 9
South Mumbai | Morning | 125 | 88.8 | 8.46 | 1.71 | 9
Thane-Mulund | Afternoon | 111 | 82.9 | 8.98 | 1.67 | 9
Thane-Mulund | Evening | 177 | 85.3 | 8.90 | 1.61 | 9
Thane-Mulund | Late night | 49 | 10.2 | 12.08 | 1.64 | 11
Thane-Mulund | Morning | 110 | 80.0 | 9.11 | 1.60 | 9
Whitefield-Marathahalli | Afternoon | 174 | 79.3 | 9.22 | 1.63 | 9
Whitefield-Marathahalli | Evening | 247 | 81.0 | 9.26 | 1.57 | 10
Whitefield-Marathahalli | Late night | 74 | 81.1 | 9.09 | 1.47 | 9
Whitefield-Marathahalli | Morning | 151 | 23.8 | 11.90 | 2.22 | 12
qualifying_cells: 23
bottleneck_rank_1: ('Andheri-Bandra West', 'Evening') | orders=294 | compliance=9.2% | late_orders=267
bottleneck_rank_2: ('Whitefield-Marathahalli', 'Morning') | orders=151 | compliance=23.8% | late_orders=115
bottleneck_rank_3: ('Koramangala-HSR', 'Afternoon') | orders=214 | compliance=59.8% | late_orders=86
lowest_nonqualifying_cell: ('Thane-Mulund', 'Late night') | orders=49 | compliance=10.2%

STAGE AND CATEGORY DIAGNOSIS
network_mean_pick=3.86 | network_mean_ride=5.40
cell: ('Andheri-Bandra West', 'Evening') | pick_mean=7.59 | pick_excess=3.73 | ride_mean=5.45 | ride_excess=0.05 | stage=picking
  category: Dairy and Eggs | orders=46 | compliance=6.5% | gap=2.7 points
  category: Fresh Produce | orders=71 | compliance=9.9% | gap=-0.7 points
  category: Home and Cleaning | orders=36 | compliance=13.9% | gap=-4.7 points
  category: Personal Care | orders=36 | compliance=11.1% | gap=-1.9 points
  category: Snacks and Beverages | orders=61 | compliance=6.6% | gap=2.6 points
  category: Staples and Grains | orders=44 | compliance=9.1% | gap=0.1 points
category_driven: no
cell: ('Whitefield-Marathahalli', 'Morning') | pick_mean=3.58 | pick_excess=-0.28 | ride_mean=8.32 | ride_excess=2.92 | stage=riding
  category: Dairy and Eggs | orders=34 | compliance=20.6% | gap=3.3 points
  category: Fresh Produce | orders=37 | compliance=29.7% | gap=-5.9 points
  category: Snacks and Beverages | orders=34 | compliance=20.6% | gap=3.3 points
category_driven: no
cell: ('Koramangala-HSR', 'Afternoon') | pick_mean=4.83 | pick_excess=0.97 | ride_mean=5.16 | ride_excess=-0.25 | stage=picking
  category: Dairy and Eggs | orders=32 | compliance=90.6% | gap=-30.8 points
  category: Fresh Produce | orders=71 | compliance=8.5% | gap=51.4 points
  category: Home and Cleaning | orders=25 | compliance=76.0% | gap=-16.2 points
  category: Personal Care | orders=20 | compliance=95.0% | gap=-35.2 points
  category: Snacks and Beverages | orders=42 | compliance=88.1% | gap=-28.3 points
  category: Staples and Grains | orders=24 | compliance=75.0% | gap=-15.2 points
category_driven: yes
  flagged_category_pick_means: Fresh Produce=7.52 | other_cell_orders=3.49

WEEK 1-2 VS WEEK 7-8 CITY TREND
Bengaluru | all | weeks_1_2_orders=562 | weeks_1_2_compliance=84.9% | weeks_7_8_orders=698 | weeks_7_8_compliance=72.6% | fall=12.2 points
Bengaluru | outside_bottlenecks | weeks_1_2_orders=475 | weeks_1_2_compliance=89.1% | weeks_7_8_orders=590 | weeks_7_8_compliance=78.0% | fall=11.1 points
Mumbai | all | weeks_1_2_orders=574 | weeks_1_2_compliance=80.8% | weeks_7_8_orders=639 | weeks_7_8_compliance=66.7% | fall=14.2 points
Mumbai | outside_bottlenecks | weeks_1_2_orders=512 | weeks_1_2_compliance=87.7% | weeks_7_8_orders=547 | weeks_7_8_compliance=77.5% | fall=10.2 points
```

### Python-to-SQL bottleneck reconciliation

| cell | orders (Python) | orders (SQL) | compliance % (Python) | compliance % (SQL) | late orders (Python) | late orders (SQL) | match |
|---|---|---|---|---|---|---|---|
| Andheri-Bandra West / Evening | 294 | 294 | 9.2 | 9.2 | 267 | 267 | yes |
| Whitefield-Marathahalli / Morning | 151 | 151 | 23.8 | 23.8 | 115 | 115 | yes |
| Koramangala-HSR / Afternoon | 214 | 214 | 59.8 | 59.8 | 86 | 86 | yes |


## Part C

### C1 — by city

| city | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| Bengaluru | 2544 | 78.9 | 9.15 |
| Mumbai | 2403 | 74.3 | 9.39 |


### C2 — by hour

| order_hour | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.3 |


### C3 — by cluster

| cluster_name | city | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|---|
| Andheri-Bandra West | Mumbai | 752 | 52.5 | 10.63 |
| Whitefield-Marathahalli | Bengaluru | 646 | 67.2 | 9.85 |
| Thane-Mulund | Mumbai | 447 | 75.2 | 9.32 |
| Koramangala-HSR | Bengaluru | 773 | 78.3 | 9.13 |
| Electronic City-Bannerghatta | Bengaluru | 439 | 80.0 | 9.21 |
| Navi Mumbai | Mumbai | 589 | 82.9 | 9.01 |
| Indiranagar-CBD | Bengaluru | 686 | 89.9 | 8.46 |
| South Mumbai | Mumbai | 615 | 92.0 | 8.27 |


### C4 — by category

| category_name | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| Fresh Produce | 1158 | 73.1 | 9.41 |
| Staples and Grains | 779 | 76.0 | 9.31 |
| Home and Cleaning | 552 | 77.0 | 9.36 |
| Dairy and Eggs | 923 | 77.4 | 9.24 |
| Snacks and Beverages | 1012 | 78.3 | 9.11 |
| Personal Care | 523 | 80.7 | 9.1 |


### C5 — three qualifying bottleneck patterns

| cluster_name | day_part | orders | compliance_pct | rnk |
|---|---|---|---|---|
| Andheri-Bandra West | Evening | 294 | 9.2 | 1 |
| Whitefield-Marathahalli | Morning | 151 | 23.8 | 2 |
| Koramangala-HSR | Afternoon | 214 | 59.8 | 3 |


### C6 — worst cluster in each city

| city | cluster_name | orders | compliance_pct |
|---|---|---|---|
| Bengaluru | Whitefield-Marathahalli | 646 | 67.2 |
| Mumbai | Andheri-Bandra West | 752 | 52.5 |


### C7 — stores more than 20 percentage points below network compliance

| store_id | store_name | orders | compliance_pct |
|---|---|---|---|
| 1 | Andheri West DS-1 | 339 | 52.2 |
| 2 | Bandra West DS-2 | 413 | 52.8 |


### C8 — weekly trend by city

| city | order_week | orders | compliance_pct |
|---|---|---|---|
| Bengaluru | 1 | 273 | 85.0 |
| Bengaluru | 2 | 289 | 84.8 |
| Bengaluru | 3 | 296 | 83.1 |
| Bengaluru | 4 | 302 | 78.5 |
| Bengaluru | 5 | 339 | 80.2 |
| Bengaluru | 6 | 347 | 77.2 |
| Bengaluru | 7 | 343 | 72.6 |
| Bengaluru | 8 | 355 | 72.7 |
| Mumbai | 1 | 287 | 83.6 |
| Mumbai | 2 | 287 | 78.0 |
| Mumbai | 3 | 297 | 75.8 |
| Mumbai | 4 | 308 | 75.6 |
| Mumbai | 5 | 288 | 74.7 |
| Mumbai | 6 | 297 | 74.7 |
| Mumbai | 7 | 317 | 62.8 |
| Mumbai | 8 | 322 | 70.5 |


### C9 — top three cells by late-order count

| cluster_name | day_part | late_orders | late_order_value_inr |
|---|---|---|---|
| Andheri-Bandra West | Evening | 267 | 100062 |
| Whitefield-Marathahalli | Morning | 115 | 39178 |
| Koramangala-HSR | Afternoon | 86 | 28377 |


### C9b — total late orders

| total_late_orders |
|---|
| 1155 |


### C10 — index selection

#### C10(a) — distinct counts

| total_orders | distinct_order_id | distinct_store_id | distinct_category_id | distinct_order_hour | distinct_day_part |
|---|---|---|---|---|---|
| 4947 | 4947 | 16 | 6 | 18 | 4 |


Selectivity table (distinct values ÷ 4,947 rows):

| column | distinct_values | total_rows | selectivity |
|---|---|---|---|
| store_id | 16 | 4947 | 0.0032 |
| category_id | 6 | 4947 | 0.0012 |
| order_hour | 18 | 4947 | 0.0036 |
| day_part | 4 | 4947 | 0.0008 |


Among store_id, category_id, order_hour and day_part, **day_part** has the lowest stand-alone selectivity (0.0008). A low-selectivity stand-alone index is usually a poor filter because it matches a large fraction of rows and therefore eliminates relatively little data. store_id and order_hour also have low individual selectivity, so the composite index is justified by their combined use in filters rather than by either column alone.

#### C10(b) — composite index

```sql
CREATE INDEX idx_orders_store_hour ON orders (store_id, order_hour);
SHOW INDEX FROM orders WHERE Key_name = 'idx_orders_store_hour';
```

| Key_name | Seq_in_index | Column_name |
|---|---:|---|
| idx_orders_store_hour | 1 | store_id |
| idx_orders_store_hour | 2 | order_hour |

#### C10(c) — left-to-right index use

- `WHERE store_id = 5`: **Yes.** The predicate uses the leftmost index column, `store_id`.
- `WHERE store_id = 5 AND order_hour = 19`: **Yes.** Both index columns are constrained in their declared left-to-right order.
- `WHERE order_hour = 19`: **No, not efficiently through this composite index.** `order_hour` is the second column and the query does not constrain the leftmost `store_id` column.

## D1 — Diagnosis

### Bottleneck pattern table

| rank | cluster | city | day part | orders | compliance % | late orders | share of all late orders (%) | slow stage | category-driven |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West | Mumbai | Evening | 294 | 9.2 | 267 | 23.1 | picking | no |
| 2 | Whitefield-Marathahalli | Bengaluru | Morning | 151 | 23.8 | 115 | 10.0 | riding | no |
| 3 | Koramangala-HSR | Bengaluru | Afternoon | 214 | 59.8 | 86 | 7.4 | picking | yes |


### H1 — "In each of the three bottleneck patterns the delay comes from one stage only."

- **Hypothesis:** Each bottleneck is dominated by exactly one delivery stage.
- **Test:** Part B `STAGE AND CATEGORY DIAGNOSIS`; compare each cell's pick and ride excess with the network means (pick = 3.86 minutes; ride = 5.40 minutes).
- **Numbers:**
  - Andheri-Bandra West / Evening: pick excess = 3.73 min; ride excess = 0.05 min; stage = picking.
  - Whitefield-Marathahalli / Morning: pick excess = -0.28 min; ride excess = 2.92 min; stage = riding.
  - Koramangala-HSR / Afternoon: pick excess = 0.97 min; ride excess = -0.25 min; stage = picking.
- **Verdict:** **Confirmed for all three patterns.** Exactly one stage in each pattern has an excess of at least 0.5 minute.

Interpretation: the first and third patterns are store-picking problems, while the second is a rider-journey problem.

### H2 — "Fresh Produce orders are slow in every cluster, not in one place only."

- **Hypothesis:** Fresh Produce is materially slower across the network outside the Koramangala-HSR Afternoon cell.
- **Test:** `-- D1-H2` in `queries.sql`; exclude Koramangala-HSR / Afternoon and compare Fresh Produce with all other categories.
- **Numbers:** Fresh Produce = 1087 orders at 77.4% compliance; all other categories = 3646 orders at 77.4% compliance; difference = 0.1 percentage points (Fresh Produce lower).
- **Verdict:** **Rejected.** The difference is under 2 percentage points.
- **Query output:**

| group | orders | compliance_pct |
|---|---|---|
| Fresh Produce | 1087 | 77.4 |
| All other categories | 3646 | 77.4 |


Interpretation: Fresh Produce is not universally slow outside the Koramangala-HSR Afternoon cell; the category-specific issue is localised to that cell.

### H3 — "The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities."

- **Hypothesis:** Removing the three bottleneck cells leaves less than a 2-point fall in each city.
- **Test:** Part B `WEEK 1-2 VS WEEK 7-8 CITY TREND`.
- **Numbers:**
- **Bengaluru:** all-orders fall = 12.2 points; outside-pattern fall = 11.1 points; fall disappearing after removal = 1.2 points. Outside-pattern decline is 11.1 points.
- **Mumbai:** all-orders fall = 14.2 points; outside-pattern fall = 10.2 points; fall disappearing after removal = 4.0 points. Outside-pattern decline is 10.2 points.
- **Verdict:** **Rejected.** The outside-pattern fall is at least 5 points in both cities.

Interpretation: removing the three cells reduces the measured fall, but a substantial decline remains in both cities and will not be addressed by these three cell-specific fixes alone.

### Diagnosis summary

The three qualifying bottlenecks are Andheri-Bandra West Evening (9.2% compliance), Whitefield-Marathahalli Morning (23.8%), and Koramangala-HSR Afternoon (59.8%). The first and third are picking delays; Whitefield-Marathahalli Morning is a riding delay. Fresh Produce is category-driven only in Koramangala-HSR Afternoon: its 71 orders have 8.5% compliance versus 59.8% for the cell overall, with mean picking time 7.52 minutes versus 3.49 minutes for other orders. The three cells contain 659 orders (13.3% of all orders) and 468 late orders (40.5% of all late orders). The broader decline remains after excluding these cells: 11.1 points in Bengaluru and 10.2 points in Mumbai.

## D2 — Dashboard specification

Dashboard name: **Regional Ops Review**. The dashboard contains exactly four sheets.

### Sheet 1 — Weekly compliance by city

- **Chart type:** Line chart.
- **Fields:** `order_week` — Dimension; `city` — Dimension (colour/line); `compliance_pct` — Measure.
- **Horizontal axis:** order_week. **Vertical axis:** compliance_pct. **Colour:** city.
- **Data source:** C8.
- **Values displayed:**

| city | order_week | orders | compliance_pct |
|---|---|---|---|
| Bengaluru | 1 | 273 | 85.0 |
| Bengaluru | 2 | 289 | 84.8 |
| Bengaluru | 3 | 296 | 83.1 |
| Bengaluru | 4 | 302 | 78.5 |
| Bengaluru | 5 | 339 | 80.2 |
| Bengaluru | 6 | 347 | 77.2 |
| Bengaluru | 7 | 343 | 72.6 |
| Bengaluru | 8 | 355 | 72.7 |
| Mumbai | 1 | 287 | 83.6 |
| Mumbai | 2 | 287 | 78.0 |
| Mumbai | 3 | 297 | 75.8 |
| Mumbai | 4 | 308 | 75.6 |
| Mumbai | 5 | 288 | 74.7 |
| Mumbai | 6 | 297 | 74.7 |
| Mumbai | 7 | 317 | 62.8 |
| Mumbai | 8 | 322 | 70.5 |


- **Director's conclusion:** Both cities' compliance deteriorates over the eight-week period, with Mumbai consistently lower at the end and both requiring wider operational attention.

### Sheet 2 — Compliance by hour

- **Chart type:** Bar chart.
- **Fields:** `order_hour` — Dimension; `compliance_pct` — Measure; `orders` — Measure (tooltip/label).
- **Horizontal axis:** order_hour. **Vertical axis:** compliance_pct. **Colour:** one neutral series, with bar labels showing orders.
- **Data source:** C2.
- **Values displayed:**

| order_hour | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.3 |


- **Director's conclusion:** Hourly performance is uneven; hour 18 has the lowest compliance among hours with at least 100 orders (72.9%), while hour 7 is highest (86.2%).

### Sheet 3 — Cluster by day-part heat map

- **Chart type:** Heat map.
- **Fields:** `cluster_name` — Dimension (rows); `day_part` — Dimension (columns); `compliance_pct` — Measure (colour intensity); `orders` — Measure (cell label).
- **Horizontal axis:** day_part. **Vertical axis:** cluster_name. **Colour:** compliance_pct; cell text: orders. Cells with fewer than 100 orders are marked `*` and should be visually muted / annotated as below the qualifying threshold.
- **Data source:** Part B task 5 (all 32 cells).
- **Values displayed:**

| cluster | day part | orders | compliance % | qualifying mark |
|---|---|---|---|---|
| Andheri-Bandra West | Afternoon | 205 | 82.0 |  |
| Andheri-Bandra West | Evening | 294 | 9.2 |  |
| Andheri-Bandra West | Late night | 87 | 79.3 | mark <100 |
| Andheri-Bandra West | Morning | 166 | 78.9 |  |
| Electronic City-Bannerghatta | Afternoon | 125 | 76.0 |  |
| Electronic City-Bannerghatta | Evening | 181 | 81.8 |  |
| Electronic City-Bannerghatta | Late night | 54 | 79.6 | mark <100 |
| Electronic City-Bannerghatta | Morning | 79 | 82.3 | mark <100 |
| Indiranagar-CBD | Afternoon | 177 | 91.0 |  |
| Indiranagar-CBD | Evening | 271 | 89.7 |  |
| Indiranagar-CBD | Late night | 82 | 84.1 | mark <100 |
| Indiranagar-CBD | Morning | 156 | 92.3 |  |
| Koramangala-HSR | Afternoon | 214 | 59.8 |  |
| Koramangala-HSR | Evening | 293 | 83.6 |  |
| Koramangala-HSR | Late night | 94 | 85.1 | mark <100 |
| Koramangala-HSR | Morning | 172 | 88.4 |  |
| Navi Mumbai | Afternoon | 158 | 80.4 |  |
| Navi Mumbai | Evening | 238 | 82.8 |  |
| Navi Mumbai | Late night | 71 | 85.9 | mark <100 |
| Navi Mumbai | Morning | 122 | 84.4 |  |
| South Mumbai | Afternoon | 174 | 94.8 |  |
| South Mumbai | Evening | 260 | 91.9 |  |
| South Mumbai | Late night | 56 | 91.1 | mark <100 |
| South Mumbai | Morning | 125 | 88.8 |  |
| Thane-Mulund | Afternoon | 111 | 82.9 |  |
| Thane-Mulund | Evening | 177 | 85.3 |  |
| Thane-Mulund | Late night | 49 | 10.2 | mark <100 |
| Thane-Mulund | Morning | 110 | 80.0 |  |
| Whitefield-Marathahalli | Afternoon | 174 | 79.3 |  |
| Whitefield-Marathahalli | Evening | 247 | 81.0 |  |
| Whitefield-Marathahalli | Late night | 74 | 81.1 | mark <100 |
| Whitefield-Marathahalli | Morning | 151 | 23.8 |  |


- **Director's conclusion:** Andheri-Bandra West Evening, Whitefield-Marathahalli Morning and Koramangala-HSR Afternoon are the three qualifying low-compliance cells; low-volume cells such as Thane-Mulund Late night are shown but excluded from ranking.

### Sheet 4 — Where the late orders come from

- **Chart type:** Pie chart.
- **Fields:** `cell_group` — Dimension (segment); `late_orders` — Measure (slice size); `share_of_all_late_orders` — Measure (segment label).
- **Segments:** The three bottleneck patterns plus All other cells. **Labels:** each segment's percentage share of all 1,155 late orders.
- **Data source:** C9 plus C9b; the three pattern counts are cross-checked against Part B.
- **Values displayed:**

| segment | late orders | share of all late orders |
|---|---|---|
| Andheri-Bandra West — Evening | 267 | 23.1% |
| Whitefield-Marathahalli — Morning | 115 | 10.0% |
| Koramangala-HSR — Afternoon | 86 | 7.4% |
| All other cells | 687 | 59.5% |


- **Director's conclusion:** The three target cells account for 468 late orders (40.5%); the remaining 687 late orders (59.5%) are outside those cells.

## D3 — Prioritised fixes

Baseline B is the compliance of all orders outside the three bottleneck patterns: **84.0%** (4288 orders). Each target brings its cell to B. Expected gain = cell orders × (B − current cell compliance %) ÷ 100, rounded to whole orders. Priority is ordered by the largest expected gain.

| priority | target cell | evidence | concrete action | target and expected gain | effort | side-effect or risk | success verification |
|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West / Evening | picking stage; pick excess 3.73 min; no category gap ≥20 pp | Add a peak-evening picker / flex picker at the Andheri-Bandra West stores; pre-stage high-frequency items and rebalance picking queues before the evening rush. | Target 84.0% (B); 294 × (84.0 − 9.2) / 100 = **220 late orders recovered** over eight weeks. | Medium — staffing and shift redesign are needed, but no new rider fleet is required. | Extra labour may be under-used outside the evening peak; schedule flexibly and monitor idle time. | Re-run Part B cell and stage analysis / C5; watch compliance rise from 9.2% toward 84.0% and pick excess fall. |
| 2 | Whitefield-Marathahalli / Morning | riding stage; ride excess 2.92 min; no category gap ≥20 pp | Increase rider availability in Whitefield-Marathahalli during the morning window; pre-position riders near the highest-demand dark stores and monitor dispatch-to-arrival travel time. | Target 84.0% (B); 151 × (84.0 − 23.8) / 100 = **91 late orders recovered** over eight weeks. | Medium — requires rider scheduling and local supply coordination. | Over-supply may increase rider idle time if morning demand is lower than forecast. | Re-run Part B cell and stage analysis / C5; watch compliance rise from 23.8% toward 84.0% and ride excess fall. |
| 3 | Koramangala-HSR / Afternoon | Picking stage; pick excess 0.97 min; Fresh Produce category-driven: 71 orders, 8.5% compliance, 51.4 pp gap; category mean pick 7.52 vs 3.49 min for other cell orders. | Create a dedicated Fresh Produce pick lane / pre-sorted produce crates in Koramangala-HSR for 11:00–15:59, with replenishment and picking slots staged before the lunch peak. | Target 84.0% (B); 214 × (84.0 − 59.8) / 100 = **52 late orders recovered** over eight weeks. | Medium — requires category-specific slotting, replenishment discipline and picker training. | Pre-sorting may increase shrinkage or rework if produce quality checks are bypassed; retain quality verification. | Re-run Part B cell/category analysis / C5 and D1-H2; watch Fresh Produce compliance rise from 8.5% and its pick mean fall. |


**Operational caveat:** these gains are scenario targets, not causal forecasts. The calculation assumes each cell can reach the outside-pattern baseline B and that recovered orders do not create new bottlenecks elsewhere. Validate with a controlled pilot before scaling.
