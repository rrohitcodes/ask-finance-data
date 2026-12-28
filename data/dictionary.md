# Data dictionary

The AI reads this file with every question. To teach it something, write it here in plain English.
All money is in thousand US dollars. All data covers 2023 and 2024 only.

## Table: costs
Monthly running costs. One row per month, region and cost type.
- month: text, 'YYYY-MM', from 2023-01 to 2024-12
- region: Brazil, Europe, India or North America
- cost_type: Freight, IT, Marketing, Raw materials or Staff
- actual: what was spent
- budget: what was planned

## Table: sales
Monthly sales. One row per month, region and product line.
- month: text, 'YYYY-MM', from 2023-01 to 2024-12
- region: Brazil, Europe, India or North America
- product_line: Crop protection or Seeds
- net_sales: sales after discounts
- budget_sales: planned net sales
- cost_of_goods: cost of making what was sold

## Business terms
- Over budget = actual minus budget. A positive number means overspent.
- Sales gap to budget = net_sales minus budget_sales. A negative number means sales missed budget.
- Gross margin = net_sales minus cost_of_goods. Gross margin % = gross margin / net_sales * 100.
- Q1 is January to March, Q2 April to June, Q3 July to September, Q4 October to December.
- "Costs" means the costs table. Use cost_of_goods only when the question is about margin or cost of goods.
- There is no profit, headcount, customer, supplier or salary data.
