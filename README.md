# WebHawk — Python Flask Cyber Security Middleware

## Authors

Or Salman 209217967  
Moria Fried 323083592

WebHawk is a Python Flask project for a cyber security course.

The idea of the project is to build a middleware server that sits between the client and a real backend server.  
Instead of sending requests directly to the backend, the client sends the request to WebHawk first.  
WebHawk checks the request, and only if it is safe, it forwards the request to the real backend.

If the request contains something suspicious, like SQL Injection, XSS, or too many requests from the same IP, WebHawk blocks it and saves a security log in the database.

The project is built with separation between routes, services and repositories.

## Technologies

Python  
Flask  
PostgreSQL  
Docker  
psycopg2  
bcrypt  
PyJWT  
requests

## Project files

The main server is in:

```text
app.py
```

The test backend server is in:

```text
test_backend.py
```

The database files are in:

```text
database/
```

The routes are in:

```text
routes/
```

The services are in:

```text
services/
```

The database access code is in:

```text
repositories/
```

## Project structure

```text
WebHawk/
├── app.py
├── requirements.txt
├── README.md
├── test_backend.py
├── routes/
├── services/
├── repositories/
└── database/
```

## Database

The project uses PostgreSQL with Docker.

There are 5 main tables:

```text
users
user_sessions
backend_registration
security_logs
rate_limit
```

The `users` table saves the registered users.

The `user_sessions` table saves JWT sessions.

The `backend_registration` table saves registered backend services and their API keys.

The `security_logs` table saves blocked requests.

The `rate_limit` table saves request counters by backend, endpoint and IP.

In the project instructions the logs table is called `logs_security`.  
In this implementation, the table is named `security_logs`, but it keeps the same data.

## How to run

The project uses PostgreSQL with Docker.

If this is the first time running the project, create the PostgreSQL container:

```powershell
docker run --name webhawk-postgres -e POSTGRES_USER=webhawk_user -e POSTGRES_PASSWORD=webhawk_password -e POSTGRES_DB=webhawk_db -p 5433:5432 -d postgres
```

If the container already exists, start it with:

```powershell
docker start webhawk-postgres
```

Check that it is running:

```powershell
docker ps
```

Install the requirements:

```powershell
pip install -r requirements.txt
```

If needed, this command can also be used:

```powershell
python -m pip install -r requirements.txt
```

Create the database tables:

```powershell
python database/init_db.py
```

Run the WebHawk server:

```powershell
python app.py
```

The WebHawk server runs on:

```text
http://127.0.0.1:5000
```

In another terminal, run the test backend:

```powershell
python test_backend.py
```

The test backend runs on:

```text
http://127.0.0.1:5001
```

## Main endpoints

```text
GET  /health
POST /auth/register
POST /auth/login
POST /auth/logout
POST /backends/register
GET  /backends
POST /security/scan
POST /security/rate-limit
POST /proxy/request
```

## Users

The project supports user registration, login and logout.

Passwords are not saved as plain text.  
They are hashed with bcrypt.

When a user logs in, the server creates a JWT token and also saves a session in the database.

The JWT secret is taken from an environment variable if it exists:

```python
JWT_SECRET = os.environ.get("JWT_SECRET", "webhawk_secret_key")
```

## Backend registration

A logged-in user can register a backend service.

When a backend is registered, WebHawk creates a unique API key for it.

The backend is saved in the `backend_registration` table.

For getting the user's backends, the token is sent in the Authorization header:

```text
Authorization: Bearer <token>
```

This is better than sending the token in the URL.

Example:

```powershell
Invoke-RestMethod -Uri "http://localhost:5000/backends" -Method GET -Headers @{Authorization="Bearer $($login.token)"}
```

## Security checks

WebHawk checks requests for:

SQL Injection  
XSS  
Rate Limiting

SQL Injection example:

```text
' OR 1=1 --
```

XSS example:

```text
<script>alert(1)</script>
```

Rate limiting is checked by backend, endpoint and IP address.  
In this project, the limit is 5 requests.

If a request is blocked, a row is saved in the `security_logs` table.

## Proxy

The main proxy endpoint is:

```text
POST /proxy/request
```

The request includes:

```text
api_key
endpoint
request_data
```

WebHawk uses the API key to find the real backend.

Then it checks:

```text
Rate Limit
SQL Injection
XSS
```

If the request is safe, WebHawk sends it to the real backend with `requests.post`.

If the request is not safe, WebHawk blocks it and saves a security log.

## Example test commands

Register user:

```powershell
Invoke-RestMethod -Uri "http://localhost:5000/auth/register" -Method POST -ContentType "application/json" -Body '{"full_name":"Final Test","email":"final@test.com","password":"Test1234"}'
```

Login:

```powershell
$login = Invoke-RestMethod -Uri "http://localhost:5000/auth/login" -Method POST -ContentType "application/json" -Body '{"email":"final@test.com","password":"Test1234"}'
```

Register backend:

```powershell
$backend = Invoke-RestMethod -Uri "http://localhost:5000/backends/register" -Method POST -ContentType "application/json" -Body (@{
    token=$login.token
    service_name="Final Backend"
    target_url="http://localhost:5001"
} | ConvertTo-Json)
```

Get backends:

```powershell
Invoke-RestMethod -Uri "http://localhost:5000/backends" -Method GET -Headers @{Authorization="Bearer $($login.token)"} | Format-List
```

Safe proxy request:

```powershell
$body = @{
    api_key = $backend.api_key
    endpoint = "/api/proxy-test"
    request_data = @{
        query = "hello final test"
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:5000/proxy/request" -Method POST -ContentType "application/json" -Body $body | Format-List
```

SQL Injection test:

```powershell
$body = @{
    api_key = $backend.api_key
    endpoint = "/api/proxy-test"
    request_data = @{
        query = "' OR 1=1 --"
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:5000/proxy/request" -Method POST -ContentType "application/json" -Body $body
```

XSS test:

```powershell
$body = @{
    api_key = $backend.api_key
    endpoint = "/api/proxy-test"
    request_data = @{
        comment = "<script>alert(1)</script>"
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:5000/proxy/request" -Method POST -ContentType "application/json" -Body $body
```

## Test results

The project was tested with:

Register user  
Login user  
Logout user  
Register backend  
Get backends with Authorization header  
Safe request through the proxy  
SQL Injection blocking  
XSS blocking  
Rate Limiting blocking  
Saving blocked requests in the database

Safe requests were forwarded to the backend successfully.

SQL Injection requests were blocked.

XSS requests were blocked.

Rate limiting blocked requests after too many requests from the same IP.

## Notes

The project uses a test backend only for checking the middleware flow.

The main goal was to show that every request goes through WebHawk before reaching the real backend.

The project follows this structure:

```text
route -> service -> repository
```

This helped keep the code organized and easier to test.
