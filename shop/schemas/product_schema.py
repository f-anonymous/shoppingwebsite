def number_or_string(minimum=0):
    return {
        "anyOf": [
            {"type": "number", "minimum": minimum},
            {"type": "string", "pattern": "^-?\\d+(\\.\\d+)?$"}
        ]
    }


def integer_or_string(minimum=0):
    return {
        "anyOf": [
            {"type": "integer", "minimum": minimum},
            {"type": "string", "pattern": "^-?\\d+$"}
        ]
    }


create_product_schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1, "maxLength": 200},
        "description": {"type": "string"},
        "price": number_or_string(0),
        "stock": integer_or_string(0),
        "image": {"type": "string"},
        "category_id": integer_or_string()
    },
    "required": ["name", "price"]
}

update_product_schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1, "maxLength": 200},
        "description": {"type": "string"},
        "price": number_or_string(0),
        "stock": integer_or_string(0),
        "image": {"type": "string"},
        "category_id": integer_or_string()
    }
}
