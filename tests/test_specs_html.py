"""
Tests for product specifications HTML rendering and prompt integration.

Tests the _build_specs_html() function and specs integration in
build_description_prompt() / _build_description_prompt().
"""

import pytest


# ============================================================================
# _build_specs_html tests (Claude API version)
# ============================================================================

class TestBuildSpecsHtmlClaude:
    """Tests for claude_api._build_specs_html()."""

    def test_build_specs_html_with_all_specs(self):
        """All 6 spec keys produce a complete HTML block."""
        from src.claude_api import _build_specs_html

        specs = {
            "weight": "50 lb",
            "volume": "32 fl oz",
            "pack_size": "12",
            "container": "Bag",
            "dimensions": '48" x 100\'',
            "size_class": "Large",
        }
        result = _build_specs_html(specs)

        assert '<div class="product-specs">' in result
        assert "<h3>" not in result
        assert "<ul>" in result
        assert "</ul>" in result
        assert "</div>" in result
        assert "<strong>Weight:</strong> 50 lb" in result
        assert "<strong>Volume:</strong> 32 fl oz" in result
        assert "<strong>Pack Size:</strong> 12" in result
        assert "<strong>Package Type:</strong> Bag" in result
        assert '<strong>Dimensions:</strong> 48" x 100\'' in result
        assert "<strong>Size:</strong> Large" in result

    def test_build_specs_html_empty_dict(self):
        """Empty dict returns empty string."""
        from src.claude_api import _build_specs_html

        assert _build_specs_html({}) == ""

    def test_build_specs_html_ordering(self):
        """Render order is weight, volume, dimensions, pack_size, container, size_class."""
        from src.claude_api import _build_specs_html

        specs = {
            "size_class": "Medium",
            "weight": "10 oz",
            "container": "Bottle",
            "volume": "16 fl oz",
            "dimensions": "6x4x2",
            "pack_size": "6",
        }
        result = _build_specs_html(specs)

        # Find positions of each label in the output
        weight_pos = result.index("Weight:")
        volume_pos = result.index("Volume:")
        dimensions_pos = result.index("Dimensions:")
        pack_size_pos = result.index("Pack Size:")
        container_pos = result.index("Package Type:")
        size_class_pos = result.index("<strong>Size:</strong>")

        assert weight_pos < volume_pos < dimensions_pos < pack_size_pos < container_pos < size_class_pos

    def test_build_specs_html_partial(self):
        """Only present keys are rendered."""
        from src.claude_api import _build_specs_html

        specs = {"weight": "25 lb", "container": "Box"}
        result = _build_specs_html(specs)

        assert "<strong>Weight:</strong> 25 lb" in result
        assert "<strong>Package Type:</strong> Box" in result
        assert "Volume" not in result
        assert "Pack Size" not in result
        assert "Dimensions" not in result
        assert "Size:" not in result

    def test_build_specs_html_skips_empty_values(self):
        """Keys with empty/falsy values are skipped."""
        from src.claude_api import _build_specs_html

        specs = {"weight": "50 lb", "volume": "", "pack_size": None}
        result = _build_specs_html(specs)

        assert "<strong>Weight:</strong> 50 lb" in result
        assert "Volume" not in result
        assert "Pack Size" not in result


# ============================================================================
# _build_specs_html tests (OpenAI API version)
# ============================================================================

class TestBuildSpecsHtmlOpenAI:
    """Tests for openai_api._build_specs_html()."""

    def test_build_specs_html_with_all_specs(self):
        """All 6 spec keys produce a complete HTML block (OpenAI version)."""
        from src.openai_api import _build_specs_html

        specs = {
            "weight": "50 lb",
            "volume": "32 fl oz",
            "pack_size": "12",
            "container": "Bag",
            "dimensions": '48" x 100\'',
            "size_class": "Large",
        }
        result = _build_specs_html(specs)

        assert '<div class="product-specs">' in result
        assert "<strong>Weight:</strong> 50 lb" in result
        assert "<strong>Size:</strong> Large" in result

    def test_build_specs_html_empty_dict(self):
        """Empty dict returns empty string (OpenAI version)."""
        from src.openai_api import _build_specs_html

        assert _build_specs_html({}) == ""

    def test_build_specs_html_ordering(self):
        """Same render order as Claude version."""
        from src.openai_api import _build_specs_html

        specs = {
            "size_class": "Medium",
            "weight": "10 oz",
            "container": "Bottle",
            "volume": "16 fl oz",
            "dimensions": "6x4x2",
            "pack_size": "6",
        }
        result = _build_specs_html(specs)

        weight_pos = result.index("Weight:")
        volume_pos = result.index("Volume:")
        dimensions_pos = result.index("Dimensions:")
        pack_size_pos = result.index("Pack Size:")
        container_pos = result.index("Package Type:")
        size_class_pos = result.index("<strong>Size:</strong>")

        assert weight_pos < volume_pos < dimensions_pos < pack_size_pos < container_pos < size_class_pos


# ============================================================================
# build_description_prompt specs integration tests
# ============================================================================

class TestBuildDescriptionPromptWithSpecs:
    """Tests for specs parameter in build_description_prompt()."""

    def test_build_description_prompt_includes_specs(self):
        """When specs are provided, prompt includes 'Product Specifications'."""
        from src.claude_api import build_description_prompt

        specs = {"weight": "50 lb", "container": "Bag"}
        prompt = build_description_prompt(
            "Test Product", "<p>Test</p>", "Pet Supplies", "Voice doc here",
            specs=specs
        )

        assert "Product Specifications" in prompt
        assert '"weight"' in prompt
        assert '"container"' in prompt

    def test_build_description_prompt_no_specs(self):
        """When specs is None, prompt has no specs section."""
        from src.claude_api import build_description_prompt

        prompt = build_description_prompt(
            "Test Product", "<p>Test</p>", "Pet Supplies", "Voice doc here"
        )

        assert "Product Specifications" not in prompt

    def test_build_description_prompt_empty_specs(self):
        """When specs is empty dict, prompt has no specs section."""
        from src.claude_api import build_description_prompt

        prompt = build_description_prompt(
            "Test Product", "<p>Test</p>", "Pet Supplies", "Voice doc here",
            specs={}
        )

        assert "Product Specifications" not in prompt


class TestBuildDescriptionPromptWithSpecsOpenAI:
    """Tests for specs parameter in _build_description_prompt() (OpenAI)."""

    def test_build_description_prompt_includes_specs(self):
        """When specs are provided, prompt includes 'Product Specifications'."""
        from src.openai_api import _build_description_prompt

        specs = {"weight": "50 lb", "container": "Bag"}
        prompt = _build_description_prompt(
            "Test Product", "<p>Test</p>", "Pet Supplies", "Voice doc here",
            specs=specs
        )

        assert "Product Specifications" in prompt
        assert '"weight"' in prompt

    def test_build_description_prompt_no_specs(self):
        """When specs is None, prompt has no specs section."""
        from src.openai_api import _build_description_prompt

        prompt = _build_description_prompt(
            "Test Product", "<p>Test</p>", "Pet Supplies", "Voice doc here"
        )

        assert "Product Specifications" not in prompt
