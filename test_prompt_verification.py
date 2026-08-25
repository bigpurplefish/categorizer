#!/usr/bin/env python3
"""
Verify that Outdoor Living appears in the prompt sent to the AI.
"""

import logging
from src.taxonomy_mapper import (
    create_ai_mapping_prompt,
    filter_shopify_categories_by_department
)
from src.taxonomy_search import fetch_shopify_taxonomy_from_github

logging.basicConfig(level=logging.WARNING)

print("Loading Shopify taxonomy...")
shopify_categories = fetch_shopify_taxonomy_from_github()

print("Creating prompt for Pavers mapping...")
our_categories = ["Landscape and Construction > Pavers and Hardscaping > Pavers"]
department = "Landscape and Construction"

prompt = create_ai_mapping_prompt(our_categories, shopify_categories, department)

# Check if Outdoor Living is in the prompt
if "Outdoor Living" in prompt:
    print("✅ 'Outdoor Living' IS in the prompt sent to AI")

    # Count how many times it appears
    count = prompt.count("Outdoor Living")
    print(f"   Found {count} occurrence(s) of 'Outdoor Living'")

    # Show context
    lines = prompt.split('\n')
    for i, line in enumerate(lines):
        if "Outdoor Living" in line:
            print(f"\n   Line {i+1}: {line.strip()}")
else:
    print("❌ 'Outdoor Living' is NOT in the prompt sent to AI")
    print("   This explains why GPT-5 can't select it!")

# Also check for Stepping Stones
if "Stepping Stones" in prompt:
    print("\n✅ 'Stepping Stones' IS in the prompt")
    count = prompt.count("Stepping Stones")
    print(f"   Found {count} occurrence(s)")

# Count Home & Garden categories shown
home_garden_count = prompt.count("Home & Garden >")
print(f"\n📊 Total 'Home & Garden' categories shown: {home_garden_count}")

# Show first few Home & Garden categories
print("\nFirst 10 Home & Garden categories in prompt:")
lines = prompt.split('\n')
hg_count = 0
for line in lines:
    if "Home & Garden >" in line:
        print(f"  {line.strip()}")
        hg_count += 1
        if hg_count >= 10:
            break

print("\nLast 10 Home & Garden categories in prompt:")
hg_lines = [line for line in lines if "Home & Garden >" in line]
for line in hg_lines[-10:]:
    print(f"  {line.strip()}")
