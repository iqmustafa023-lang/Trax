"""Start Trax:  python run.py   then open http://127.0.0.1:8000"""

import uvicorn

from app import config, database

if __name__ == "__main__":
    database.create_tables()
    uvicorn.run("app.main:app", host=config.HOST, port=config.PORT, reload=True)
