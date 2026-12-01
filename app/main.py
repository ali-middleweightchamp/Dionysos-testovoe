import sqlite3
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from app.db import get_db, init_db
from app.schemas import ProductCreate


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/products", status_code=201)
def create_product(product: ProductCreate, db: sqlite3.Connection = Depends(get_db)):
    try:
        with db:
            db.execute(
                "INSERT INTO products (sku, name) VALUES (?, ?)",
                (product.sku, product.name),
            )

    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Товар с таким sku уже есть")
    return {"sku": product.sku, "name": product.name, "qty": 0}



@app.get("/products")
def show_products(db: sqlite3.Connection = Depends(get_db)):
    result = db.execute("SELECT sku, name, qty FROM products")
    rows = result.fetchall() #забрать все найденные строки сразу в виде списка [row1, row2, ...]
    return [dict(row) for row in rows]

