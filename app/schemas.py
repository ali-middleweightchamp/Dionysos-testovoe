from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints

class ProductCreate(BaseModel):
    sku: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
    #Поле name должно быть строкой; сначала обрежь у неё лишние пробелы по краям, а потом проверь, что в ней остался хотя бы 1 символ
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] 

class QtyChange(BaseModel):
    qty: Annotated[int, Field(strict=True, gt=0, le=1_000_000)]

    