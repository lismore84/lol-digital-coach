from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router

app = FastAPI(
    title="LOL Digital Coach",
    description="英雄联盟数字教练系统 - BP预测与阵容推荐",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
async def root():
    return {
        "name": "LOL Digital Coach",
        "version": "0.1.0",
        "endpoints": {
            "champions": "/api/v1/champions",
            "stats": "/api/v1/stats",
            "predict_slot": "/api/v1/predict/slot",
            "predict_composition": "/api/v1/predict/composition",
            "predict_full_bp": "/api/v1/predict/full-bp",
        }
    }
