"""Product model for the Gravity Product API."""

from dataclasses import dataclass, field
from datetime import datetime
from beartype import beartype
import json
from typing import Any


@beartype
class Dimension:
    """Represents a product dimension like color or size."""

    name: str  # e.g., "color" or "size".
    values: dict[str, str]  # e.g. {"100": "Red", "200": "Blue"}

    def __init__(self, name: str, values: dict[str, str]):
        self.name = name
        self.values = values

    def __repr__(self) -> str:
        return (
            f"Dimension(name='{self.name}', values={json.dumps(self.values, indent=2)})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert Dimension to a dictionary for JSON serialization."""
        return {"name": self.name, "values": self.values}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Dimension":
        """Create Dimension from a dictionary."""
        return cls(name=data["name"], values=data["values"])


@beartype
@dataclass
class Variant:
    """Represents a single product variant (SKU). More generic."""

    sku: str | None = None

    price: float | None = None
    availability: bool | None = False

    attributes: list[str] = field(default_factory=list)  # e.g., ["54321", "4", "0"]
    readable_attributes: list[str] = field(
        default_factory=list
    )  # e.g., ["Red", "32", "Small"]

    def __str__(self) -> str:
        return f"{self.sku} {tuple(self.readable_attributes)} {self.price}"  # Made it an f-string

    def to_dict(self) -> dict[str, Any]:
        """Convert Variant to a dictionary for JSON serialization."""
        return {
            "sku": self.sku,
            "price": self.price,
            "availability": self.availability,
            "attributes": self.attributes,
            "readable_attributes": self.readable_attributes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Variant":
        """Create Variant from a dictionary."""
        return cls(
            sku=data.get("sku"),
            price=data.get("price"),
            availability=data.get("availability", False),
            attributes=data.get("attributes", []),
            readable_attributes=data.get("readable_attributes", []),
        )


@beartype
@dataclass
class Product:
    """Product model for Global Catalog."""

    # Required fields
    gvt_id: int | None = None
    url: str = ""
    source: str = ""
    title: str = ""
    active: bool = True

    source_id: str | None = None
    source_category: str | None = None

    # source_sub_id: str | None = None
    brand: str | None = None
    description: str | None = None

    shipping: dict[str, Any] | None = field(default_factory=dict)

    # General product info
    price: str | None = None
    # thumbnail: str | None = None # Main image URL for the product
    # image_urls: list[str] | None = field(default_factory=list)

    # ratings
    rating: float | None = None
    number_of_ratings: int | None = None
    reviews: list[Any] = field(default_factory=list)

    # Variant information
    dimensions: list[Dimension] = field(default_factory=list)  # e.g., ["color", "size"]
    # primary_dimension: int = 0  # Seems to be always 0 and can be ignored.
    image_urls_by_primary_dimension: dict[str, list[str]] | None = field(
        default_factory=dict
    )  # e.g., {"color": ["https://example.com/image1.jpg", "https://example.com/image2.jpg"]}
    variants: list[Variant] = field(default_factory=list)

    additional_fields: dict[str, Any] = field(default_factory=dict)

    # Auto-generated fields
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @beartype
    def to_orm_dict(self) -> dict[str, Any]:
        """Convert to dictionary for ORM insertion, trusting SQLAlchemy to handle serialization."""
        orm_dict = {
            "url": self.url,
            "source": self.source,
            "title": self.title,
            "active": self.active,
            "source_id": self.source_id,
            "source_category": self.source_category,
            "brand": self.brand,
            "description": self.description,
            "shipping": self.shipping,
            "rating": self.rating,
            "number_of_ratings": self.number_of_ratings,
            "reviews": self.reviews,
            "dimensions": [d.to_dict() for d in self.dimensions],
            "image_urls_by_primary_dimension": self.image_urls_by_primary_dimension,
            "variants": [v.to_dict() for v in self.variants],
            "additional_fields": self.additional_fields,
        }
        # Only include gvt_id if it's not None. This is important for letting the DB auto-generate it.
        if self.gvt_id is not None:
            orm_dict["gvt_id"] = self.gvt_id
        return orm_dict

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Product":
        """Create Product from a dictionary (e.g., from ORM)."""
        # Parse datetime strings if they exist
        created_at = data.get("created_at")
        if created_at and isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        updated_at = data.get("updated_at")
        if updated_at and isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        # Handle reviews data structure - ensure it's a list
        reviews_data = data.get("reviews", [])
        if isinstance(reviews_data, dict) and "review" in reviews_data:
            # Structure: {"review": [...]}
            reviews_list = reviews_data["review"]
        elif isinstance(reviews_data, list):
            # Structure: [...]
            reviews_list = reviews_data
        else:
            # No reviews or unknown structure
            reviews_list = []

        return cls(
            gvt_id=data.get("gvt_id"),
            url=data.get("url") or "",
            source=data.get("source") or "",
            title=data.get("title") or "",
            active=data.get("active", True),
            source_id=data.get("source_id"),
            source_category=data.get("source_category"),
            brand=data.get("brand"),
            description=data.get("description"),
            shipping=data.get("shipping"),
            rating=data.get("rating"),
            number_of_ratings=data.get("number_of_ratings"),
            reviews=reviews_list,
            dimensions=(
                [Dimension.from_dict(d) for d in data.get("dimensions", [])]
                if data.get("dimensions")
                else []
            ),
            image_urls_by_primary_dimension=data.get("image_urls_by_primary_dimension"),
            variants=(
                [Variant.from_dict(v) for v in data.get("variants", [])]
                if data.get("variants")
                else []
            ),
            additional_fields=data.get("additional_fields", {}),
            created_at=created_at,
            updated_at=updated_at,
        )

    @beartype
    def __str__(self) -> str:
        """Return a comprehensive string representation of the product."""
        repr_str = ""

        for key, value in self.__dict__.items():
            repr_str += f"  {key}: {str(value)[:200]}" + "\n"

        return repr_str


    @beartype
    def full_str(self) -> str:
        """Return a comprehensive string representation of the product."""
        repr_str = ""

        for key, value in self.__dict__.items():
            if key == "dimensions" and isinstance(value, list) and value:
                repr_str += "  dimensions:\n"
                for dim in value:
                    repr_str += f"    {dim.name}: {dim.values!r}\n"
                continue
            if (
                key == "image_urls_by_primary_dimension"
                and isinstance(value, dict)
                and value
            ):
                repr_str += "  image_urls_by_primary_dimension:\n"
                for dim_id, urls in value.items():
                    repr_str += f"    {dim_id}: {urls}\n"
                continue
            if key == "variants" and isinstance(value, list) and value:
                repr_str += "  variants:\n"
                for idx, v in enumerate(value):
                    repr_str += f"    [{idx:2}]: {v}\n"
                continue
            flat_value = value
            try:
                serialized = json.dumps(flat_value, separators=(",", ":"), ensure_ascii=False)
            except TypeError:
                serialized = str(flat_value)
            repr_str += f"  {key}: {serialized}\n"

        return repr_str
