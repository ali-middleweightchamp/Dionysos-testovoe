import sqlite3
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from app.db import get_db, init_db
from app.schemas import ProductCreate, QtyChange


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



@app.post("/products/{sku}/receive")
def receive(sku: str, body: QtyChange, db: sqlite3.Connection = Depends(get_db)):
    with db:
        cursor = db.execute(
            """
            UPDATE products
            SET qty = qty + ?
            WHERE sku = ?
            """,
            (body.qty, sku)
        )

        # Если запрос не затронул ни одной строки, такого товара нет
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Товар с таким SKU не найден")

        db.execute(
            "INSERT INTO movements (sku, type, qty) VALUES (?, ?, ?)",
            (sku, "receive", body.qty),
        )

        row = db.execute(
            "SELECT sku, name, qty FROM products WHERE sku = ?", (sku,)
        ).fetchone()
    return dict(row)


@app.post("/products/{sku}/ship")
def ship(sku: str, body: QtyChange, db: sqlite3.Connection = Depends(get_db)):
    with db:
        cursor = db.execute(
            """
            UPDATE products
            SET qty = qty - ?
            WHERE sku = ? AND qty >= ?
            """,
            (body.qty, sku, body.qty)
        )
        row = db.execute("SELECT sku, name, qty FROM products WHERE sku = ?", (sku,)).fetchone()

        # Если запрос не затронул ни одной строки — такого товара в базе нет
        if cursor.rowcount == 0:
            if row is None:
                raise HTTPException(status_code=404, detail="Товар с таким SKU не найден")
            if row: #Если товар есть но списание больше кол-ва
                raise HTTPException(status_code=409, detail=f"Недостаточно товара: остаток {row['qty']}")

        db.execute(
            "INSERT INTO movements (sku, type, qty) VALUES (?, ?, ?)",
            (sku, "ship", body.qty),
        )    
            
    return dict(row)


@app.get("/products/{sku}/history")
def history(sku: str, db: sqlite3.Connection = Depends(get_db)):
    product_exists = db.execute("SELECT sku FROM products WHERE sku = ?", (sku,)).fetchone()
    if product_exists is None:
        raise HTTPException(status_code=404, detail="Товар не найден")

    movement = db.execute(
        "SELECT id, type, qty, created_at FROM movements WHERE sku = ? ORDER BY id DESC", (sku,)
        ).fetchall()
    return [dict(row) for row in movement]