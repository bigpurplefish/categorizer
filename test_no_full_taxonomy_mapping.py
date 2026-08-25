#!/usr/bin/env python3
"""
Test that full 114-category mapping NEVER happens automatically.

This verifies the fix where deleting the taxonomy mapping cache will NOT
trigger a full 114-category remap during initial loading.
"""

import logging
from unittest.mock import MagicMock, patch
from src.taxonomy_mapper import get_or_create_taxonomy_mapping

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

def test_no_cache_returns_empty():
    """Test that when cache doesn't exist, we return empty dict instead of mapping all 114 categories."""
    print("\n" + "="*80)
    print("TEST: No Cache Should Return Empty Dict")
    print("="*80)

    # Mock Shopify categories
    mock_shopify_categories = [
        {"id": "gid://shopify/TaxonomyCategory/test-1", "fullName": "Test > Category"}
    ]

    # Mock API key and other params
    api_key = "test-key"
    provider = "claude"
    model = "test-model"
    taxonomy_path = "../shared-docs/PRODUCT_TAXONOMY.md"

    # Patch load_mapping_cache to return None (no cache)
    with patch('src.taxonomy_mapper.load_mapping_cache', return_value=None):
        # Patch compute_file_hash to avoid file system access
        with patch('src.taxonomy_mapper.compute_file_hash', return_value="test_hash"):
            # Patch compute_taxonomy_hash
            with patch('src.taxonomy_mapper.compute_taxonomy_hash', return_value="test_hash"):
                # Call get_or_create_taxonomy_mapping WITHOUT categories_to_map
                # This simulates initial taxonomy loading when cache doesn't exist
                result = get_or_create_taxonomy_mapping(
                    our_taxonomy_path=taxonomy_path,
                    shopify_categories=mock_shopify_categories,
                    api_key=api_key,
                    provider=provider,
                    model=model,
                    status_fn=None,
                    force_remap=False,
                    categories_to_map=None  # NOT input-scoped mode
                )

                # Verify result is empty dict (not 114 mappings)
                if result == {}:
                    print("✅ PASS: Returns empty dict when cache doesn't exist")
                    print("✅ No full 114-category mapping was triggered")
                    return True
                else:
                    print(f"❌ FAIL: Expected empty dict, got {len(result)} mappings")
                    print("❌ Full taxonomy mapping may have been triggered!")
                    return False


def test_cache_exists_returns_cache():
    """Test that when cache exists, we return it."""
    print("\n" + "="*80)
    print("TEST: Existing Cache Should Be Returned")
    print("="*80)

    # Mock Shopify categories
    mock_shopify_categories = [
        {"id": "gid://shopify/TaxonomyCategory/test-1", "fullName": "Test > Category"}
    ]

    # Mock existing cache
    mock_cache = {
        "version": "1.0",
        "shopify_taxonomy_hash": "test_hash",
        "our_taxonomy_hash": "test_hash",
        "mappings": {
            "Test > Category": {
                "shopify_id": "gid://shopify/TaxonomyCategory/test-1",
                "confidence": "high"
            }
        }
    }

    api_key = "test-key"
    provider = "claude"
    model = "test-model"
    taxonomy_path = "../shared-docs/PRODUCT_TAXONOMY.md"

    # Patch load_mapping_cache to return mock cache
    with patch('src.taxonomy_mapper.load_mapping_cache', return_value=mock_cache):
        with patch('src.taxonomy_mapper.compute_file_hash', return_value="test_hash"):
            with patch('src.taxonomy_mapper.compute_taxonomy_hash', return_value="test_hash"):
                result = get_or_create_taxonomy_mapping(
                    our_taxonomy_path=taxonomy_path,
                    shopify_categories=mock_shopify_categories,
                    api_key=api_key,
                    provider=provider,
                    model=model,
                    status_fn=None,
                    force_remap=False,
                    categories_to_map=None
                )

                # Verify result is the cached mappings
                if result == mock_cache["mappings"]:
                    print("✅ PASS: Returns cached mappings when cache exists")
                    print(f"✅ Returned {len(result)} mappings from cache")
                    return True
                else:
                    print(f"❌ FAIL: Expected cached mappings, got different result")
                    return False


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("TESTING: NO AUTOMATIC FULL TAXONOMY MAPPING")
    print("="*80)
    print("\nVerifying that deleting taxonomy cache will NOT trigger")
    print("automatic mapping of all 114 categories.\n")

    results = []
    results.append(("No Cache Returns Empty", test_no_cache_returns_empty()))
    results.append(("Cache Exists Returns Cache", test_cache_exists_returns_cache()))

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        print("✅ Full 114-category mapping will NEVER happen automatically")
        print("✅ Only input-scoped mapping (categories from input file) will be used")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    exit(main())
