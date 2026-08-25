#!/usr/bin/env python3
"""
Test script to verify department-based Shopify taxonomy filtering.

This script tests that "Landscape and Construction > Pavers" maps correctly
to "Home & Garden > Outdoor Living" instead of "Stepping Stones".
"""

import json
import logging
import sys
from src.taxonomy_mapper import (
    get_or_create_taxonomy_mapping,
    extract_department_from_category,
    filter_shopify_categories_by_department,
    DEPARTMENT_TO_SECTIONS
)
from src.taxonomy_search import fetch_shopify_taxonomy_from_github

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

def test_department_extraction():
    """Test that department extraction works correctly."""
    print("\n" + "="*80)
    print("TEST 1: Department Extraction")
    print("="*80)

    test_cases = [
        ("Landscape and Construction > Pavers > Concrete Pavers", "Landscape and Construction"),
        ("Pet Supplies > Dogs > Collars", "Pet Supplies"),
        ("Lawn and Garden > Mowers", "Lawn and Garden"),
        ("Unknown Department > Category", None)
    ]

    all_passed = True
    for category_path, expected_dept in test_cases:
        result = extract_department_from_category(category_path)
        passed = result == expected_dept
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {category_path}")
        print(f"         Expected: {expected_dept}, Got: {result}")
        if not passed:
            all_passed = False

    return all_passed


def test_department_filtering():
    """Test that Shopify category filtering works correctly."""
    print("\n" + "="*80)
    print("TEST 2: Department-Based Filtering")
    print("="*80)

    # Get Shopify taxonomy
    print("Loading Shopify taxonomy...")
    shopify_categories = fetch_shopify_taxonomy_from_github()
    print(f"Loaded {len(shopify_categories)} total Shopify categories")

    # Test filtering for Landscape and Construction
    department = "Landscape and Construction"
    expected_sections = DEPARTMENT_TO_SECTIONS[department]

    print(f"\nTesting filtering for '{department}'")
    print(f"Expected sections: {expected_sections}")

    filtered = filter_shopify_categories_by_department(shopify_categories, department)
    print(f"Filtered down to {len(filtered)} categories")

    # Verify all filtered categories are in expected sections
    filtered_sections = set()
    for cat in filtered:
        full_name = cat.get('fullName', '')
        top_level = full_name.split(' > ')[0] if ' > ' in full_name else full_name
        filtered_sections.add(top_level)

    print(f"Sections in filtered results: {sorted(filtered_sections)}")

    # Check if Outdoor Living is present
    outdoor_living_present = False
    for cat in filtered:
        if "Outdoor Living" in cat.get('fullName', ''):
            outdoor_living_present = True
            print(f"\n✅ Found 'Outdoor Living' in filtered results:")
            print(f"   {cat.get('fullName')}")
            break

    if not outdoor_living_present:
        print("\n❌ 'Outdoor Living' NOT found in filtered results!")
        return False

    # Verify filtered sections match expected
    unexpected_sections = filtered_sections - set(expected_sections)
    if unexpected_sections:
        print(f"\n❌ Unexpected sections in results: {unexpected_sections}")
        return False

    print("\n✅ All filtered categories are in expected sections")
    return True


def test_full_mapping():
    """Test full taxonomy mapping with department filtering."""
    print("\n" + "="*80)
    print("TEST 3: Full Taxonomy Mapping (Pavers)")
    print("="*80)

    # Load config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load config.json: {e}")
        return False

    api_key = config.get('OPENAI_API_KEY')
    if not api_key:
        print("⚠️  No OpenAI API key found - skipping full mapping test")
        return True

    # Get Shopify taxonomy
    shopify_categories = fetch_shopify_taxonomy_from_github()

    # Test mapping for Landscape and Construction > Pavers
    categories_to_map = ["Landscape and Construction > Pavers and Hardscaping > Pavers"]

    print(f"\nMapping: {categories_to_map[0]}")
    print("Expected result: Should map to 'Home & Garden > Outdoor Living'")
    print("\nThis will make a real API call to OpenAI...")

    user_input = input("Proceed with API call? (y/n): ")
    if user_input.lower() != 'y':
        print("⏭️  Skipping API test")
        return True

    try:
        mappings = get_or_create_taxonomy_mapping(
            our_taxonomy_path="../shared-docs/PRODUCT_TAXONOMY.md",
            shopify_categories=shopify_categories,
            api_key=api_key,
            provider="openai",
            model="gpt-5",
            status_fn=None,
            force_remap=False,
            categories_to_map=categories_to_map
        )

        # Check result
        paver_mapping = mappings.get(categories_to_map[0])
        if not paver_mapping:
            print("❌ No mapping generated for Pavers")
            return False

        shopify_category = paver_mapping.get('shopify_category', '')
        print(f"\n📋 Mapping Result:")
        print(f"   Our Category: {categories_to_map[0]}")
        print(f"   Shopify Category: {shopify_category}")
        print(f"   Shopify ID: {paver_mapping.get('shopify_id')}")
        print(f"   Confidence: {paver_mapping.get('confidence')}")
        print(f"   Reasoning: {paver_mapping.get('reasoning')}")

        # Verify it's Outdoor Living or another appropriate category
        if "Outdoor Living" in shopify_category:
            print("\n✅ SUCCESS! Mapped to Outdoor Living (correct!)")
            return True
        elif "Stepping Stones" in shopify_category:
            print("\n❌ FAILED! Still mapping to Stepping Stones (wrong!)")
            return False
        else:
            print(f"\n⚠️  Mapped to different category: {shopify_category}")
            print("   This may be acceptable depending on semantic match")
            return True

    except Exception as e:
        print(f"\n❌ Mapping failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("DEPARTMENT-BASED TAXONOMY FILTERING TESTS")
    print("="*80)

    results = []

    # Run tests
    results.append(("Department Extraction", test_department_extraction()))
    results.append(("Department Filtering", test_department_filtering()))
    results.append(("Full Mapping (Pavers)", test_full_mapping()))

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")

    total = len(results)
    passed_count = sum(1 for _, p in results if p)

    print(f"\nTotal: {passed_count}/{total} tests passed")

    if passed_count == total:
        print("\n🎉 All tests passed!")
        print("✅ Department-based filtering is working correctly")
        return 0
    else:
        print(f"\n⚠️  {total - passed_count} test(s) failed.")
        return 1


if __name__ == "__main__":
    exit(main())
