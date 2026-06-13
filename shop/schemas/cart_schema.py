add_cart_schema = {
    "type": "object",
    "properties": {
        "product_id": {"type": "integer"},
        "quantity": {"type": "integer", "minimum": 1}
    },
    "required": ["product_id"]
}

update_cart_schema = {
    "type": "object",
    "properties": {
        "quantity": {"type": "integer", "minimum": 0}
    },
    "required": ["quantity"]
}
