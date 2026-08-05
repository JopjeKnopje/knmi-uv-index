from datetime import datetime
import logging

import msgspec
from dataclasses import dataclass

import structlog
import os
import httpx

BASE_URL = "https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files"

log = structlog.get_logger()


@dataclass
class FileEntry:
    filename: str
    size: int
    created: datetime

@dataclass
class FileList:
    files: list[FileEntry]


@dataclass
class Shit:
    result_count: int


def request() -> httpx.Response:
    resp = httpx.request("GET", BASE_URL, params={"maxKeys": 2, "sorting": "desc"}, headers={"Authorization": API_KEY})
    if resp.status_code != 200:
        log.error("error")
    return resp

def read_file() -> str:
    with open("response.json", "r") as f:
        d = f.read(1000)
    return d



def main():
    API_KEY = os.environ.get("API_KEY")
    if API_KEY is None:
        raise IndexError("$API_KEY not set")
    else:
        log.info("loaded $API_KEY from environment")


    resp = read_file()

    data = msgspec.json.decode(resp.encode('utf-8'), type=Shit)
    log.info(data)




if __name__ == "__main__":
    main()
