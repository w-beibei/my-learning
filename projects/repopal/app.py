from fastapi import FastAPI

app = FastAPI()


@app.get("/hello")
def hello():
    return {"message": "这是一个普通的后端接口", "step": 1}

@app.get("/health")
def health():
    return {"ok": True}