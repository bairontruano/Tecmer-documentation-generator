from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/items")
async def create_item() -> dict[str, str]:
    return {"detail": "created"}


class ItemService:
    def hidden_helper(self) -> None:
        return None
