import uvicorn
from fastapi import FastAPI

from app.routes.masterclass import router as masterclass_router
from app.routes.onboarding import router as onboarding_router


app = FastAPI(
    title="Automatizacion Onboarding PDC",
    description="Webhook y envio manual de emails de onboarding para Madre Selva.",
    version="1.0.0",
)

app.include_router(onboarding_router)
app.include_router(masterclass_router)


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
