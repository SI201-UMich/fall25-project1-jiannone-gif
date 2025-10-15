"""
SI 201 - Project 1
Author: James Iannone
Student ID: REPLACE_WITH_YOUR_UM_ID
Email: REPLACE_WITH_YOUR_EMAIL@umich.edu
Collaborators: None
GenAI used: ChatGPT for planning, code scaffolding, and diagram generation.

This program reads SampleSuperstore.csv, performs two calculations that each
use at least three columns, writes results to .csv and .txt files, and includes
unit tests and a function diagram.
"""

import csv, json, math, os
from typing import List, Dict, Any
from collections import defaultdict

CSV_FILE = "SampleSuperstore.csv"

# Map of canonical column names to actual CSV headers
HEADER_MAP = {
    "Region": "Region",
    "Sales": "Sales",
    "Profit": "Profit",
    "Discount": "Discount",
    "Category": "Category"
}

def H(col: str) -> str:
    return HEADER_MAP.get(col, col)

# ---------- Helpers ----------
def to_number(s: str):
    """Convert text to int/float if possible."""
    if s is None: return s
    if isinstance(s, (int, float)): return s
    t = str(s).replace(',', '').strip()
    if not t: return s
    try:
        return float(t) if '.' in t else int(t)
    except ValueError:
        return s

def load_csv(filename: str) -> List[Dict[str, Any]]:
    """Read CSV → list of dicts with numeric conversion."""
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return [{k: to_number(v) for k, v in row.items()} for row in reader]

# ---------- Calculation 1 ----------
def calc_avg_profit_and_margin_by_region(data):
    region_stats = defaultdict(lambda: {'profit_sum': 0, 'orders': 0, 'margin_sum': 0, 'margin_count': 0})
    for rec in data:
        region = rec.get(H('Region'))
        profit, sales = rec.get(H('Profit')), rec.get(H('Sales'))
        if region is None or not isinstance(profit, (int, float)): continue
        region_stats[region]['profit_sum'] += profit
        region_stats[region]['orders'] += 1
        if isinstance(sales, (int, float)) and sales != 0:
            region_stats[region]['margin_sum'] += profit / sales
            region_stats[region]['margin_count'] += 1
    result = {}
    for r, v in region_stats.items():
        avg_p = v['profit_sum']/v['orders']
        avg_m = v['margin_sum']/v['margin_count'] if v['margin_count'] else float('nan')
        result[r] = {'avg_profit_per_order': round(avg_p,2), 'avg_profit_margin': round(avg_m,4)}
    return result

# ---------- Calculation 2 ----------
def _disc_bin(x):
    if not isinstance(x, (int, float)): return "Unknown"
    return "0–9.9%" if x<0.1 else "10–19.9%" if x<0.2 else "20%+"

def calc_sales_by_discount_and_category(data):
    nested = defaultdict(lambda: defaultdict(float))
    for rec in data:
        cat, sales, disc = rec.get(H('Category')), rec.get(H('Sales')), rec.get(H('Discount'))
        if not isinstance(sales, (int, float)) or cat is None: continue
        nested[cat][_disc_bin(disc)] += sales
    return {c:{b:round(v,2) for b,v in d.items()} for c,d in nested.items()}

# ---------- Writers ----------
def write_results_to_csv(results, filename):
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['key','subkey','value'])
        for k, sub in sorted(results.items()):
            for sk,v in sorted(sub.items()):
                w.writerow([k, sk, v])

def write_summary_txt(c1, c2, filename):
    top = max(c1.items(), key=lambda x:x[1]['avg_profit_per_order'])[0]
    with open(filename,'w',encoding='utf-8') as f:
        f.write("Average Profit and Margin by Region\n")
        for r,v in c1.items():
            f.write(f"{r}: profit/order={v['avg_profit_per_order']} margin={v['avg_profit_margin']}\n")
        f.write(f"\nTop region by profit/order: {top}\n\nSales by Discount Bin within Category\n")
        for c,bins in c2.items():
            f.write(f"{c}\n")
            for b,v in bins.items():
                f.write(f"  {b}: ${v}\n")

# ---------- Tests ----------
import unittest
class TestProject(unittest.TestCase):
    def setUp(self):
        self.data=[
            {'Region':'West','Sales':100,'Profit':20,'Category':'Tech','Discount':0.1},
            {'Region':'West','Sales':200,'Profit':60,'Category':'Office','Discount':0.25},
            {'Region':'East','Sales':100,'Profit':-10,'Category':'Tech','Discount':0.0},
        ]
    def test_profit_avg(self):
        res=calc_avg_profit_and_margin_by_region(self.data)
        self.assertIn('West',res)
    def test_sales_bins(self):
        res=calc_sales_by_discount_and_category(self.data)
        self.assertIn('Tech',res)
    def test_unknown_disc(self):
        res=calc_sales_by_discount_and_category([{'Category':'Tech','Sales':50,'Discount':None}])
        self.assertEqual(res['Tech']['Unknown'],50)
    def test_zero_sales_skip(self):
        res=calc_avg_profit_and_margin_by_region([{'Region':'W','Sales':0,'Profit':10}])
        self.assertAlmostEqual(res['W']['avg_profit_per_order'],10.0,places=1)

# ---------- Main ----------
def main():
    data=load_csv(CSV_FILE)
    c1=calc_avg_profit_and_margin_by_region(data)
    c2=calc_sales_by_discount_and_category(data)
    write_results_to_csv(c1,"results_avg_profit_region.csv")
    write_results_to_csv(c2,"results_sales_by_discount_category.csv")
    write_summary_txt(c1,c2,"results_summary.txt")

if __name__=="__main__":
    unittest.main(exit=False,verbosity=2)
    print("\n--- Generating outputs ---")
    main()
    print("Done! Files written.")