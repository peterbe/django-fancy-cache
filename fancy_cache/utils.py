import hashlib
import json
import time
import typing
import zlib


def md5(x) -> str:
    return hashlib.md5(x.encode("utf-8")).hexdigest()


def filter_remembered_urls(
    remembered_urls: typing.Dict[str, typing.Tuple[str, int]],
) -> typing.Dict[str, typing.Tuple[str, int]]:
    """
    Filter out any expired URLs from Fancy Cache's remembered urls.
    """
    now = int(time.time())
    # TODO: Remove the check for tuple in a future release as it will
    # no longer be needed once the new dictionary structure {url: (cache_key, expiration_time)}
    # has been implemented.
    remembered_urls = {
        key: value
        for key, value in remembered_urls.items()
        if isinstance(value, tuple) and value[1] > now
    }
    return remembered_urls


def load_remembered_urls(
    cached_remembered_urls: typing.Union[
        None, bytes, typing.Dict[str, typing.Any]
    ],
) -> typing.Dict[str, typing.Any]:
    """
    Turn the value stored under REMEMBERED_URLS_KEY back into a dict.

    With FANCY_COMPRESS_REMEMBERED_URLS the value is zlib-compressed JSON,
    otherwise it is the dict itself. It is detected by type rather than by
    the setting, so turning compression on or off keeps the URLs already
    remembered.

    JSON has no tuples, so each (cache_key, expiration_time) pair comes back
    as a list. It is turned back into a tuple, which is the shape
    filter_remembered_urls keeps.
    """
    if cached_remembered_urls is None:
        return {}
    if isinstance(cached_remembered_urls, bytes):
        decoded = json.loads(zlib.decompress(cached_remembered_urls).decode())
        return {
            url: tuple(value) if isinstance(value, list) else value
            for url, value in decoded.items()
        }
    return cached_remembered_urls


def dump_remembered_urls(
    remembered_urls: typing.Dict[str, typing.Any], compress: bool
) -> typing.Union[bytes, typing.Dict[str, typing.Any]]:
    """
    Turn the remembered URLs dict into the value to store under
    REMEMBERED_URLS_KEY.

    With compress=True (FANCY_COMPRESS_REMEMBERED_URLS) that is the dict as
    zlib-compressed JSON, which is smaller but costs CPU on every write.
    Otherwise it is the dict itself. load_remembered_urls reverses this.
    """
    if compress:
        return zlib.compress(json.dumps(remembered_urls).encode())
    return remembered_urls
