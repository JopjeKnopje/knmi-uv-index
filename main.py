from datetime import datetime
from httpx import Response
from pathlib import Path

import msgspec
from dataclasses import dataclass

import structlog
import os
import httpx

BASE_URL = (
    "https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files"
)

log = structlog.get_logger()


@dataclass
class FileURL:
    temporaryDownloadUrl: str


@dataclass
class FileEntry:
    filename: str
    size: int
    created: datetime


@dataclass
class PaginatedFiles:
    resultCount: int
    files: list[FileEntry]


@dataclass
class KnmiAPI:
    api_key: str
    endpoint: str

    def _http_get(
        self, path: str = "", params: dict[str, int | str] | None = None
    ) -> Response:
        url = f"{BASE_URL}{path}"

        # Gnarly
        headers = {"Authorization": self.api_key}

        return httpx.request(
            "GET", url, params=params, headers=headers, follow_redirects=True
        ).raise_for_status()

    def get_dataset_list(self) -> PaginatedFiles:
        params = {"maxKeys": 2, "sorting": "desc"}
        content = self._http_get(params=params).content
        return msgspec.json.decode(content, type=PaginatedFiles)

    def get_temporary_download_url(self, path: Path) -> str:
        url_path = f"/{path.as_posix()}/url"
        content = self._http_get(url_path).content
        file_url = msgspec.json.decode(content, type=FileURL)
        return file_url.temporaryDownloadUrl

    def get_file(self, url: str) -> str:
        return (
            httpx.request("GET", url, follow_redirects=True)
            .raise_for_status()
            .content.decode("utf-8")
        )


def get_txt_file(file_page: PaginatedFiles) -> Path:
    # TODO: Maybe check for matching `created` date?
    for f in file_page.files:
        # find first matching txt file in list
        p = Path(f.filename)
        if p.suffix == ".txt":
            return p
    raise FileNotFoundError(".txt file not found")


@dataclass
class ForecastLine:
    # instead of storing a float, we just x10 it. since its only got one decimal
    sunny: int
    cloudy: int


@dataclass
class Forecast:
    lines: list[ForecastLine]


def parse_value_line(line: str) -> ForecastLine:
    digits = line.split(sep=" ")
    if len(digits) != 2:
        raise Exception("parser line count does not match")

    ints: list[int] = []
    for d in digits:
        val = int(float(d) * 10)
        ints.append(val)

    return ForecastLine(*ints)


def parse_knmi_file(content: str) -> Forecast:
    lines = content.splitlines()
    fc_lines: list[ForecastLine] = []

    for i, line in enumerate(lines, 0):
        # first line contains a datecode, we don't really care about that.
        if i > 0:
            fc_lines.append(parse_value_line(line))
    return Forecast(lines=fc_lines)


def main():
    API_KEY = os.environ.get("API_KEY")
    if API_KEY is None:
        raise IndexError("$API_KEY not set")
    else:
        log.info("loaded $API_KEY from environment")

    api = KnmiAPI(API_KEY, BASE_URL)

    files = api.get_dataset_list()
    path = get_txt_file(files)
    download_url = api.get_temporary_download_url(path)

    content = api.get_file(download_url)

    fc = parse_knmi_file(content)
    log.info(fc)


if __name__ == "__main__":
    main()
