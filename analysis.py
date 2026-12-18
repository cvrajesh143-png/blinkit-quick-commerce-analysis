from generate_data import build_dataset
data = build_dataset()

def day_part(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"

def segment_stats(rows):
    n = len(rows)
    if n == 0:
        return (0, 0.0, 0.0, 0.0, None)
    compliant = 0
    total = 0
    frequencies = {}
    for row in rows:
        value = row["delivery_minutes"]
        total += value
        if value <= 10:
            compliant += 1
        frequencies[value] = frequencies.get(value, 0) + 1
    mean = total / n
    squared = 0.0
    for row in rows:
        squared += (row["delivery_minutes"] - mean) ** 2
    std_dev = (squared / n) ** 0.5
    mode = min(frequencies)
    highest = frequencies[mode]
    for value in frequencies:
        if frequencies[value] > highest:
            highest = frequencies[value]
            mode = value
    return (n, 100.0 * compliant / n, mean, std_dev, mode)

def print_table(title, groups, sort_key=None):
    print("\n" + title)
    print("segment | orders | compliance_pct | mean_delivery | std_dev | mode")
    keys = list(groups.keys())
    if sort_key is not None:
        keys.sort(key=sort_key)
    else:
        keys.sort()
    for key in keys:
        stats = segment_stats(groups[key])
        print("{} | {} | {:.1f} | {:.2f} | {:.2f} | {}".format(
            key, stats[0], stats[1], stats[2], stats[3], stats[4]))

clusters = {}
for c in data["clusters"]:
    clusters[c["cluster_id"]] = (c["cluster_name"], c["city"])
stores = {}
store_lookup = {}
for s in data["dark_stores"]:
    cluster_name, city = clusters[s["cluster_id"]]
    stores[s["store_id"]] = (s["store_name"], cluster_name, city)
    store_lookup[s["store_id"]] = s
categories = {}
for c in data["categories"]:
    categories[c["category_id"]] = c["category_name"]
orders = data["orders"]

print("DAY PART BOUNDARIES")
for hour in [6, 10, 11, 15, 16, 20, 21, 23]:
    print("{}: {}".format(hour, day_part(hour)))
day_mismatches = 0
for row in orders:
    if row["day_part"] != day_part(row["order_hour"]):
        day_mismatches += 1
print("stored_day_part_mismatches: {}".format(day_mismatches))

print("\nSTORE LOOKUPS AND UNORDERED STORES")
stores_with_orders = set()
for row in orders:
    stores_with_orders.add(row["store_id"])
for store_id in stores:
    if store_id not in stores_with_orders:
        print("zero_order_store: {} | {}".format(store_id, stores[store_id][0]))
print("total_orders: {}".format(len(orders)))

print("\nALL-ORDER STATISTICS")
print("all_orders_stats: {}".format(segment_stats(orders)))
flag_disagreements = 0
for row in orders:
    computed = 1 if row["delivery_minutes"] <= 10 else 0
    if computed != row["within_10_min"]:
        flag_disagreements += 1
print("computed_flag_disagreements: {}".format(flag_disagreements))

by_hour = {}
by_cluster = {}
by_category = {}
by_day_part = {}
by_cell = {}
for row in orders:
    hour = row["order_hour"]
    cluster_name = stores[row["store_id"]][1]
    category_name = categories[row["category_id"]]
    part = day_part(row["order_hour"])
    cell = (cluster_name, part)
    for grouping, key in [(by_hour, hour), (by_cluster, cluster_name),
                          (by_category, category_name), (by_day_part, part),
                          (by_cell, cell)]:
        if key not in grouping:
            grouping[key] = []
        grouping[key].append(row)

print_table("BY HOUR", by_hour)
eligible_hours = []
for hour in by_hour:
    if len(by_hour[hour]) >= 100:
        eligible_hours.append((segment_stats(by_hour[hour])[1], hour))
eligible_hours.sort()
print("eligible_hour_lowest_compliance: hour {} | {:.1f}%".format(eligible_hours[0][1], eligible_hours[0][0]))
print("eligible_hour_highest_compliance: hour {} | {:.1f}%".format(eligible_hours[-1][1], eligible_hours[-1][0]))
print_table("BY CLUSTER", by_cluster)
print_table("BY CATEGORY", by_category)
print_table("BY DAY PART", by_day_part)

print("\nALL 32 CLUSTER-DAY-PART CELLS")
print("cluster | day_part | orders | compliance_pct | mean_delivery | std_dev | mode")
cell_keys = list(by_cell.keys())
cell_keys.sort()
for key in cell_keys:
    stats = segment_stats(by_cell[key])
    print("{} | {} | {} | {:.1f} | {:.2f} | {:.2f} | {}".format(
        key[0], key[1], stats[0], stats[1], stats[2], stats[3], stats[4]))
qualifying = []
nonqualifying = []
for key in by_cell:
    n = len(by_cell[key])
    if n >= 100:
        qualifying.append((segment_stats(by_cell[key])[1], key))
    else:
        nonqualifying.append((segment_stats(by_cell[key])[1], key, n))
print("qualifying_cells: {}".format(len(qualifying)))
bottlenecks = []
for rank in range(1, 4):
    best_index = 0
    for i in range(1, len(qualifying)):
        if qualifying[i][0] < qualifying[best_index][0]:
            best_index = i
    selected = qualifying.pop(best_index)
    bottlenecks.append(selected[1])
    rows = by_cell[selected[1]]
    late = 0
    for row in rows:
        if row["delivery_minutes"] > 10:
            late += 1
    print("bottleneck_rank_{}: {} | orders={} | compliance={:.1f}% | late_orders={}".format(
        rank, selected[1], len(rows), selected[0], late))
lowest_nonqual = nonqualifying[0]
for item in nonqualifying:
    if item[0] < lowest_nonqual[0]:
        lowest_nonqual = item
print("lowest_nonqualifying_cell: {} | orders={} | compliance={:.1f}%".format(
    lowest_nonqual[1], lowest_nonqual[2], lowest_nonqual[0]))

all_stats = segment_stats(orders)
all_pick = sum(row["pick_minutes"] for row in orders) / len(orders)
all_ride = sum(row["ride_minutes"] for row in orders) / len(orders)
print("\nSTAGE AND CATEGORY DIAGNOSIS")
print("network_mean_pick={:.2f} | network_mean_ride={:.2f}".format(all_pick, all_ride))
for cell in bottlenecks:
    rows = by_cell[cell]
    pick_mean = sum(row["pick_minutes"] for row in rows) / len(rows)
    ride_mean = sum(row["ride_minutes"] for row in rows) / len(rows)
    pick_excess = pick_mean - all_pick
    ride_excess = ride_mean - all_ride
    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage = "picking"
    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage = "riding"
    else:
        stage = "neither"
    print("cell: {} | pick_mean={:.2f} | pick_excess={:.2f} | ride_mean={:.2f} | ride_excess={:.2f} | stage={}".format(
        cell, pick_mean, pick_excess, ride_mean, ride_excess, stage))
    cell_compliance = segment_stats(rows)[1]
    category_groups = {}
    for row in rows:
        name = categories[row["category_id"]]
        if name not in category_groups:
            category_groups[name] = []
        category_groups[name].append(row)
    category_driven = False
    flagged_categories = []
    for name in sorted(category_groups):
        cat_rows = category_groups[name]
        if len(cat_rows) >= 20:
            cat_compliance = segment_stats(cat_rows)[1]
            gap = cell_compliance - cat_compliance
            print("  category: {} | orders={} | compliance={:.1f}% | gap={:.1f} points".format(
                name, len(cat_rows), cat_compliance, gap))
            if gap >= 20:
                category_driven = True
                flagged_categories.append((name, cat_rows))
    print("category_driven: {}".format("yes" if category_driven else "no"))
    for name, cat_rows in flagged_categories:
        other_rows = []
        for row in rows:
            if categories[row["category_id"]] != name:
                other_rows.append(row)
        cat_pick = sum(row["pick_minutes"] for row in cat_rows) / len(cat_rows)
        other_pick = sum(row["pick_minutes"] for row in other_rows) / len(other_rows)
        print("  flagged_category_pick_means: {}={:.2f} | other_cell_orders={:.2f}".format(
            name, cat_pick, other_pick))

print("\nWEEK 1-2 VS WEEK 7-8 CITY TREND")
for city in ["Bengaluru", "Mumbai"]:
    city_rows = []
    outside_rows = []
    for row in orders:
        if stores[row["store_id"]][2] == city:
            city_rows.append(row)
            cell = (stores[row["store_id"]][1], day_part(row["order_hour"]))
            if cell not in bottlenecks:
                outside_rows.append(row)
    for label, source in [("all", city_rows), ("outside_bottlenecks", outside_rows)]:
        early = [r for r in source if r["order_week"] in [1, 2]]
        late = [r for r in source if r["order_week"] in [7, 8]]
        early_stats = segment_stats(early)
        late_stats = segment_stats(late)
        fall = early_stats[1] - late_stats[1]
        print("{} | {} | weeks_1_2_orders={} | weeks_1_2_compliance={:.1f}% | weeks_7_8_orders={} | weeks_7_8_compliance={:.1f}% | fall={:.1f} points".format(
            city, label, early_stats[0], early_stats[1], late_stats[0], late_stats[1], fall))
