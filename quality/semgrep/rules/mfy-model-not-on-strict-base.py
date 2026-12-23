import pydantic
from pydantic import BaseModel

from commons.models import StrictBaseModel


# ruleid: mfy-model-not-on-strict-base
class Order(BaseModel):
    id: str


# ruleid: mfy-model-not-on-strict-base
class Customer(pydantic.BaseModel):
    name: str


# ruleid: mfy-model-not-on-strict-base
class Line(BaseModel, frozen=True):
    sku: str


# ruleid: mfy-model-not-on-strict-base
class Mixed(Mixin, BaseModel):
    sku: str


# ok: mfy-model-not-on-strict-base
class Invoice(StrictBaseModel):
    id: str


# ok: mfy-model-not-on-strict-base
class OrderError(Exception):
    pass
