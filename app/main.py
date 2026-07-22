from datetime import date, time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mansion Booking Sample")

FACILITIES = [
    {"id": "guest-room", "name": "ゲストルーム"},
    {"id": "party-room", "name": "パーティルーム"},
    {"id": "parking", "name": "来客用駐車場"},
]


class BookingCreate(BaseModel):
    facility_id: str
    booking_date: date
    start: time
    end: time
    resident: str


class Booking(BookingCreate):
    id: int


_bookings: list[Booking] = []
_next_id = 1


@app.get("/")
def root():
    return {"message": "Mansion Booking Sample", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/facilities")
def list_facilities():
    return FACILITIES


@app.get("/bookings")
def list_bookings() -> list[Booking]:
    return _bookings


@app.post("/bookings", status_code=201)
def create_booking(req: BookingCreate) -> Booking:
    global _next_id

    if req.facility_id not in {f["id"] for f in FACILITIES}:
        raise HTTPException(404, "施設が見つかりません")

    if req.start >= req.end:
        raise HTTPException(400, "開始時刻は終了時刻より前にしてください")

    for b in _bookings:
        if (
            b.facility_id == req.facility_id
            and b.booking_date == req.booking_date
            and req.start < b.end
            and b.start < req.end
        ):
            raise HTTPException(409, "その時間帯はすでに予約されています")

    booking = Booking(id=_next_id, **req.model_dump())
    _bookings.append(booking)
    _next_id += 1
    return booking


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: int):
    global _bookings

    if not any(b.id == booking_id for b in _bookings):
        raise HTTPException(404, "予約が見つかりません")

    _bookings = [b for b in _bookings if b.id != booking_id]
