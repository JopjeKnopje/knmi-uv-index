import structlog
import os
import httpx

BASE_URL = "https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files"

log = structlog.get_logger()

def main():
    API_KEY = os.environ.get("API_KEY")
    if API_KEY is None:
        raise IndexError("$API_KEY not set")
    else:
        log.info("loaded $API_KEY from environment")

    resp = httpx.request("GET", BASE_URL, params={"maxKeys":"2", "sorting":"desc"}, headers={"Authorization": API_KEY})
    if resp.status_code != 400:
        log.error("error")
    log.info(resp)


if __name__ == "__main__":
    main()
