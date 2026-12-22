from orders.adapters import Clock
from orders.adapters.mongo import MongoOrderRepository, StoreError
from orders.models import Order

from ..adapters.files import FileLoader


def bad_built_in_function(url):
    # ruleid: mfy-adapter-built-in-service
    repo = MongoOrderRepository(url)
    return repo


def bad_returned(url):
    # ruleid: mfy-adapter-built-in-service
    return Clock()


async def bad_in_async(url):
    # ruleid: mfy-adapter-built-in-service
    return MongoOrderRepository(url)


def bad_relative_import():
    # ruleid: mfy-adapter-built-in-service
    return FileLoader()


def good_injected(repo):
    # ok: mfy-adapter-built-in-service
    return repo.get("o-1")


def good_default_parameter(url, repo=None):
    # ok: mfy-adapter-built-in-service
    repo = repo or MongoOrderRepository(url)
    return repo


def good_raise():
    # ok: mfy-adapter-built-in-service
    raise StoreError("unavailable")


def good_model():
    # ok: mfy-adapter-built-in-service
    return Order()


# ok: mfy-adapter-built-in-service
module_level = MongoOrderRepository("module level")
