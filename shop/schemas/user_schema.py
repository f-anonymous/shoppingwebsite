register_schema = {
    "type": "object",
    "properties": {
        "username": {"type": "string", "minLength": 3, "maxLength": 80},
        "email": {"type": "string", "pattern": "^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$"},
        "password": {"type": "string", "minLength": 6},
        "full_name": {"type": "string", "maxLength": 120},
        "address": {"type": "string"},
        "phone": {"type": "string", "pattern": "^[0-9+\\-\\s()]{7,20}$"}
    },
    "required": ["username", "email", "password"]
}

login_schema = {
    "type": "object",
    "properties": {
        "username": {"type": "string"},
        "password": {"type": "string"}
    },
    "required": ["username", "password"]
}

profile_update_schema = {
    "type": "object",
    "properties": {
        "full_name": {"type": "string", "maxLength": 120},
        "address": {"type": "string"},
        "phone": {"type": "string", "pattern": "^[0-9+\\-\\s()]{7,20}$"},
        "email": {"type": "string", "pattern": "^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$"}
    }
}
