def build_success_response(message: str, data=None) -> dict:
    return {
        "success": True,
        "message": message,
        "data": data,
    }


def build_list_response(message: str, data: list, total: int, skip: int, limit: int) -> dict:
    return {
        "success": True,
        "message": message,
        "data": data,
        "meta": {
            "total": total,
            "skip": skip,
            "limit": limit,
        },
    }
