from datetime import datetime, timezone
from http import HTTPStatus
from typing import Any, Optional

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

import database
import models
import schemas


app = FastAPI(
    title="API He thong Dat cho Dich vu Cham soc Thu cung",
    description="CRUD quan ly khoang chuong luu tru thu cung.",
)


@app.on_event("startup")
def on_startup():
    models.Base.metadata.create_all(bind=database.engine)


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


def standard_response(
    request: Request,
    status_code: int,
    message: str,
    data: Optional[Any] = None,
    error: Optional[str] = None,
) -> schemas.StandardResponse:
    return schemas.StandardResponse(
        statusCode=status_code,
        message=message,
        error=error,
        data=data,
        path=request.url.path,
        timestamp=datetime.now(timezone.utc),
    )


def error_name(status_code: int) -> str:
    return HTTPStatus(status_code).phrase


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=standard_response(
            request=request,
            status_code=exc.status_code,
            message=str(exc.detail),
            error=error_name(exc.status_code),
            data=None,
        ).model_dump(mode="json"),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    messages = []
    for item in exc.errors():
        field = ".".join(str(part) for part in item["loc"][1:])
        messages.append(f"{field}: {item['msg']}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=standard_response(
            request=request,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Du lieu dau vao khong hop le",
            error="; ".join(messages) or "Unprocessable Entity",
            data=None,
        ).model_dump(mode="json"),
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=standard_response(
            request=request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Da xay ra loi may chu",
            error="Internal Server Error",
            data=None,
        ).model_dump(mode="json"),
    )


@app.post(
    "/boarding-slots",
    response_model=schemas.StandardResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_boarding_slot(
    request: Request,
    slot: schemas.BoardingSlotCreate,
    db: Session = Depends(get_db),
):
    try:
        existing_slot = (
            db.query(models.BoardingSlot)
            .filter(models.BoardingSlot.slot_number == slot.slot_number)
            .first()
        )
        if existing_slot:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Slot number already exists",
            )

        db_slot = models.BoardingSlot(**slot.model_dump(mode="json"))
        db.add(db_slot)
        db.commit()
        db.refresh(db_slot)

        return standard_response(
            request=request,
            status_code=status.HTTP_201_CREATED,
            message="Them khoang luu tru thanh cong",
            data=schemas.BoardingSlotResponse.model_validate(db_slot),
        )
    except HTTPException:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slot number already exists",
        )
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Khong the luu du lieu",
        )


@app.get("/boarding-slots", response_model=schemas.StandardResponse)
def get_boarding_slots(request: Request, db: Session = Depends(get_db)):
    slots = db.query(models.BoardingSlot).all()
    return standard_response(
        request=request,
        status_code=status.HTTP_200_OK,
        message="Lay danh sach thanh cong",
        data=[schemas.BoardingSlotResponse.model_validate(slot) for slot in slots],
    )


@app.get("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def get_boarding_slot(
    request: Request,
    slot_id: int,
    db: Session = Depends(get_db),
):
    db_slot = (
        db.query(models.BoardingSlot)
        .filter(models.BoardingSlot.id == slot_id)
        .first()
    )
    if not db_slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Boarding slot not found",
        )

    return standard_response(
        request=request,
        status_code=status.HTTP_200_OK,
        message="Lay thong tin thanh cong",
        data=schemas.BoardingSlotResponse.model_validate(db_slot),
    )


@app.put("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def update_boarding_slot(
    request: Request,
    slot_id: int,
    slot: schemas.BoardingSlotUpdate,
    db: Session = Depends(get_db),
):
    try:
        db_slot = (
            db.query(models.BoardingSlot)
            .filter(models.BoardingSlot.id == slot_id)
            .first()
        )
        if not db_slot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Boarding slot not found",
            )

        update_data = slot.model_dump(mode="json", exclude_unset=True)

        if (
            "slot_number" in update_data
            and update_data["slot_number"] != db_slot.slot_number
        ):
            existing_slot = (
                db.query(models.BoardingSlot)
                .filter(models.BoardingSlot.slot_number == update_data["slot_number"])
                .first()
            )
            if existing_slot:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Slot number already exists",
                )

        for key, value in update_data.items():
            setattr(db_slot, key, value)

        db.commit()
        db.refresh(db_slot)

        return standard_response(
            request=request,
            status_code=status.HTTP_200_OK,
            message="Cap nhat khoang luu tru thanh cong",
            data=schemas.BoardingSlotResponse.model_validate(db_slot),
        )
    except HTTPException:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slot number already exists",
        )
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Khong the cap nhat du lieu",
        )


@app.delete("/boarding-slots/{slot_id}", response_model=schemas.StandardResponse)
def delete_boarding_slot(
    request: Request,
    slot_id: int,
    db: Session = Depends(get_db),
):
    try:
        db_slot = (
            db.query(models.BoardingSlot)
            .filter(models.BoardingSlot.id == slot_id)
            .first()
        )
        if not db_slot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Boarding slot not found",
            )

        db.delete(db_slot)
        db.commit()

        return standard_response(
            request=request,
            status_code=status.HTTP_200_OK,
            message="Xoa khoang luu tru thanh cong",
            data=None,
        )
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Khong the xoa du lieu",
        )
