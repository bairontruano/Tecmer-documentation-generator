from fastapi import APIRouter

router = APIRouter()


@router.get("/demo")
def read_demo() -> dict[str, str]:
    return {"demo": "value"}
