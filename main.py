from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from typing import List
import os
import re

app = FastAPI(title="Bajaj_Finserv_Submission")

FULL_NAME = os.getenv("FULL_NAME", "nikita simlote")
DOB_DDMMYYYY = os.getenv("DOB_DDMMYYYY", "21122003")
EMAIL = os.getenv("EMAIL", "nikitasimlote2003@gmail.com")
ROLL = os.getenv("ROLL_NUMBER", "22BBS0069")

class BFHLRequest(BaseModel):
    data: List[str]

class BFHLResponse(BaseModel):
    is_success: bool
    user_id: str
    email: str
    roll_number: str
    odd_numbers: List[str]
    even_numbers: List[str]
    alphabets: List[str]
    special_characters: List[str]
    sum: str
    concat_string: str

NUM_RE = re.compile(r"[+-]?\d+$")
ALPHA_RE = re.compile(r"[A-Za-z]+$")

def is_int_str(s: str) -> bool:
    return bool(NUM_RE.fullmatch(s))

def is_alpha_str(s: str) -> bool:
    return bool(ALPHA_RE.fullmatch(s))

def alternating_caps_reversed(all_letters_in_order: List[str]) -> str:
    baseline = [ch.upper() for ch in all_letters_in_order]
    baseline.reverse()
    out_chars = []
    for i, ch in enumerate(baseline):
        out_chars.append(ch.upper() if i % 2 == 0 else ch.lower())
    return "".join(out_chars)

def failure_response() -> dict:
    return {
        "is_success": False,
        "user_id": f"{FULL_NAME.strip().lower().replace(' ', '_')}_{DOB_DDMMYYYY}",
        "email": EMAIL,
        "roll_number": ROLL,
        "odd_numbers": [],
        "even_numbers": [],
        "alphabets": [],
        "special_characters": [],
        "sum": "0",
        "concat_string": ""
    }

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=200, content=failure_response())

@app.post("/bfhl", response_model=BFHLResponse)
def bfhl(payload: BFHLRequest):
    if not payload.data:
        return BFHLResponse(**failure_response())
    try:
        even_numbers: List[str] = []
        odd_numbers: List[str] = []
        alphabets: List[str] = []
        special_characters: List[str] = []
        total_sum = 0
        all_letters_in_order: List[str] = []
        for item in payload.data:
            if is_int_str(item):
                n = int(item)
                total_sum += n
                (even_numbers if n % 2 == 0 else odd_numbers).append(item)
            elif is_alpha_str(item):
                alphabets.append(item.upper())
                all_letters_in_order.extend(list(item))
            else:
                special_characters.append(item)
        concat_string = alternating_caps_reversed(all_letters_in_order)
        user_id = f"{FULL_NAME.strip().lower().replace(' ', '_')}_{DOB_DDMMYYYY}"
        return BFHLResponse(
            is_success=True,
            user_id=user_id,
            email=EMAIL,
            roll_number=ROLL,
            odd_numbers=odd_numbers,
            even_numbers=even_numbers,
            alphabets=alphabets,
            special_characters=special_characters,
            sum=str(total_sum),
            concat_string=concat_string,
        )
    except Exception:
        return BFHLResponse(**failure_response())

@app.get("/")
def health():
    return {"status": "ok"}
