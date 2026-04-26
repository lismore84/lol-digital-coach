import sys
sys.stdout = open('server_log.txt', 'w')
sys.stderr = sys.stdout

import uvicorn
print("Starting uvicorn...")
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=8000,
    log_level="info",
)
