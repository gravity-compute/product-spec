# Product Spec

## product.py

Defines the core data models for the Gravity Product API:

### Dimension
Represents product attributes like color or size.
- `name`: Attribute name (e.g., "color", "size")
- `values`: Dictionary mapping IDs to readable values (e.g., {"100": "Red", "200": "Blue"})

### Variant
Represents a single product SKU with specific attributes.
- `sku`: Stock keeping unit identifier
- `price`: Product price
- `availability`: Stock availability status
- `attributes`: List of attribute IDs (e.g., ["54321", "4", "0"])
- `readable_attributes`: Human-readable attribute values (e.g., ["Red", "32", "Small"])

### Product
Main product model containing all product information.
- **Identity**: `gvt_id`, `url`, `source`, `source_id`
- **Content**: `title`, `brand`, `description`, `source_category`
- **Pricing**: `price`, `shipping`
- **Reviews**: `rating`, `number_of_ratings`, `reviews`
- **Variants**: `dimensions`, `variants`, `image_urls_by_primary_dimension`
- **Metadata**: `active`, `additional_fields`, `created_at`, `updated_at`

All models include serialization methods (`to_dict`, `from_dict`) and use `@beartype` decorators for type safety.
