from fastapi import FastAPI

app = FastAPI(
    title='Test API',
    description='A simple test API',
    version='1.0.0'
)

@app.get('/')
async def root():
    """Root endpoint"""
    return {'message': 'Hello World'}

@app.get('/health')
async def health_check():
    """Health check endpoint"""
    return {'status': 'healthy'}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        'test_app:app',
        host='0.0.0.0',
        port=8000,
        log_level='info',
        access_log=True
    )