import time
from fastapi import HTTPException, status

requests = {}


def rate_limit(api_key_id: int):
    current_time = time.time()

    if api_key_id not in requests:
        requests[api_key_id] = {"count": 1, "start_time": current_time}
        return

    request_data = requests[api_key_id]
    reset_time = current_time - request_data["start_time"]

    if reset_time >= 60:
        request_data["count"] = 1
        request_data["start_time"] = current_time
        return

    if request_data["count"] >= 10:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="API Request Limit Exceeded, Please Try Again Later ",
        )

    request_data["count"] += 1
