import uvicorn


def create_uvicorn():
    uvicorn.run(
        "api.app:app",
        host="127.0.0.1",
        port=18082,
        reload=True,
    )

if __name__ == '__main__':
    create_uvicorn()
