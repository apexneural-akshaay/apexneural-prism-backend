# FastAPI Backend - Job Application API

This is the FastAPI backend for the job application management system with Google Sheets and Drive integration.

## 🚀 Quick Start

### 1. Setup Virtual Environment

**IMPORTANT**: Create a fresh virtual environment in the `backend` directory.

```bash
cd backend

# Remove old venv if it exists (if you moved from old structure)
# rm -rf venv  # Linux/Mac
# Remove-Item -Recurse -Force venv  # Windows PowerShell

# Create new virtual environment
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

#### **IMPORTANT**: Never commit `.env` files to version control!

**Your configuration is already mostly set up!** You just need to add your Google service account JSON.

1. **The `.env` file already contains your working configuration** for:
   - ✅ Google Drive folder ID
   - ✅ Webhook URLs (apexneural.cloud)
   - ✅ Google Sheets URLs
   - ✅ Server configuration

2. **What you need to add**:

   **Google Service Account** (REQUIRED):
   - Create a service account in [Google Cloud Console](https://console.cloud.google.com/)
   - Enable Google Drive API and Google Sheets API
   - Download the JSON key file
   - **Copy the entire JSON content as a single line** to `GOOGLE_SERVICE_ACCOUNT_INFO` in your `.env` file

   **Example** (replace with your actual JSON):
   ```env
   GOOGLE_SERVICE_ACCOUNT_INFO={"type":"service_account","project_id":"your-project","private_key_id":"...","private_key":"-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n","client_email":"...","client_id":"...","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_x509_cert_url":"https://www.googleapis.com/robot/v1/metadata/x509/..."}
   ```

   **Grant permissions**:
   - Share your Google Drive folder with the service account email
   - Share all Google Sheets with the service account email (editor access)

   **Quick Setup Script** (Windows):
   ```powershell
   .\setup_service_account.ps1
   ```
   This script will guide you through adding your service account JSON safely.

#### Required Permissions:
- Google Drive: Service account needs write access to the specified folder
- Google Sheets: Service account needs write access to all specified sheets
- Webhooks: Endpoints must accept POST requests with JSON payloads

#### Validate Your Setup:
After setting up your `.env` file, test the configuration:

```bash
cd backend
python -c "
from config.settings import settings
print('✅ Configuration loaded successfully!')
print(f'📁 Google Drive Folder: {settings.GOOGLE_DRIVE_FOLDER_ID}')
print(f'🔗 File Upload Webhook: {settings.FILE_UPLOAD_WEBHOOK_URL[:50]}...')
print(f'📊 Sheets configured: {bool(settings.DEFAULT_SHEET_URL)}')
print(f'⚙️ API Base URL: {settings.API_BASE_URL}')
if not settings.GOOGLE_SERVICE_ACCOUNT_INFO:
    print('❌ Add GOOGLE_SERVICE_ACCOUNT_INFO to .env file')
else:
    print('✅ Service Account configured')
"
```

### 4. Security Best Practices

#### **NEVER commit sensitive data:**
- `.env` files are already in `.gitignore`
- Service account keys contain sensitive private keys
- Webhook URLs might contain authentication tokens

#### **Environment-specific configuration:**
- Use different service accounts for dev/staging/production
- Restrict service account permissions to minimum required
- Use environment variables in production deployment
- Rotate service account keys regularly

#### **Production deployment:**
- Set `DEBUG=False` in production
- Use HTTPS URLs for all webhook endpoints
- Configure CORS properly for your frontend domain
- Monitor API usage and set up alerts

### 5. Start the Server

**Option A: Using the startup script (Recommended)**
```bash
python start_backend.py
```

**Option B: Using uvicorn directly (FastAPI)**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

**Option C: Using Python directly**
```bash
python main.py
```

All methods use **uvicorn** (the ASGI server for FastAPI) under the hood.

## 📚 API Endpoints

### Health Check
- **GET** `/api/health`
- Returns server health status

### Google Sheets
- **GET** `/api/sheet-data?url=<sheet_url>` - Get sheet data (optional URL parameter)
- **GET** `/api/round1-data` - Get Round 1 interview data
- **GET** `/api/round2-data` - Get Round 2 interview data
- **GET** `/api/final-decision-data` - Get final decision data

### Google Drive
- **GET** `/api/drive-files` - List all files in Google Drive folder
- **DELETE** `/api/drive-files/{file_id}` - Delete a file from Google Drive

### Job Requirements
- **POST** `/api/submit-requirement` - Submit job requirement with PDF file
  - Form data: `role`, `job_description`, `location`, `jd_file` (PDF file)

## 📖 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc

## 🔧 Configuration

All configuration is loaded from the `.env` file using `python-dotenv`. The following settings are available:

- `GOOGLE_DRIVE_FOLDER_ID`: Google Drive folder ID
- `GOOGLE_SERVICE_ACCOUNT_INFO`: Google Service Account JSON (as string)
- `FILE_UPLOAD_WEBHOOK_URL`: Webhook URL for file uploads
- `WEBHOOK_URL`: Main webhook URL
- `DEFAULT_SHEET_URL`: Default Google Sheets URL
- `ROUND1_SHEET_URL`: Round 1 interview sheet URL
- `ROUND2_SHEET_URL`: Round 2 interview sheet URL
- `FINAL_DECISION_SHEET_URL`: Final decision sheet URL
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 5000)
- `DEBUG`: Debug mode (default: True)

## 📁 Project Structure

```
backend/
├── config/           # Configuration module
│   ├── __init__.py
│   └── settings.py   # Settings and environment variables
├── services/         # Business logic services
│   ├── __init__.py
│   ├── drive_service.py    # Google Drive operations
│   ├── sheets_service.py   # Google Sheets operations
│   └── webhook_service.py  # Webhook operations
├── routers/          # API routes
│   ├── __init__.py
│   ├── health.py           # Health check endpoint
│   ├── sheets.py           # Google Sheets endpoints
│   ├── drive.py            # Google Drive endpoints
│   └── requirements.py     # Job requirements endpoint
├── main.py           # FastAPI application
├── start_backend.py  # Startup script
├── requirements.txt  # Python dependencies
└── .env             # Environment variables (not committed)
```

## 🔒 Security

- **Never commit `.env` file to version control**
- All sensitive credentials are stored in `.env` file
- Service account credentials are loaded from environment variables
- CORS is configured to allow frontend requests

## 🧪 Testing

### Test Health Endpoint
```bash
curl http://localhost:5000/api/health
```

### Test Sheet Data Endpoint
```bash
curl http://localhost:5000/api/sheet-data
```

### Test Submit Requirement (with file)
```bash
curl -X POST http://localhost:5000/api/submit-requirement \
  -F "role=Software Engineer" \
  -F "job_description=Job description here" \
  -F "location=Remote" \
  -F "jd_file=@path/to/file.pdf"
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Make sure you're running from the `backend` directory
2. **Environment Variables**: Verify `.env` file exists and contains all required variables
3. **Google API Errors**: Check service account credentials and permissions
4. **CORS Errors**: Verify CORS settings in `main.py` allow your frontend URL
5. **Port Conflicts**: Change `PORT` in `.env` if port 5000 is in use
6. **Virtual Environment Issues**: If you get path errors, delete `venv` and create a new one

### Virtual Environment Issues

If you see errors like:
```
Fatal error in launcher: Unable to create process using '...my-vite-react-app\backend\venv\Scripts\python.exe'
```

This means the venv was created in the old location. Fix it by:

```bash
# Delete old venv
Remove-Item -Recurse -Force venv  # Windows PowerShell
# or
rm -rf venv  # Linux/Mac

# Create new venv
python -m venv venv

# Activate
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## 🚀 Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use a production WSGI server like Gunicorn with Uvicorn workers:
   ```bash
   pip install gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:5000
   ```
3. Configure proper CORS settings (replace `["*"]` with specific frontend URL)
4. Use environment variables for all sensitive data
5. Set up proper logging
6. Configure HTTPS
7. Use a reverse proxy (nginx) for production

## 📝 Notes

- **FastAPI uses uvicorn** as the ASGI server
- All startup methods (`start_backend.py`, `python main.py`, or `uvicorn` directly) use uvicorn
- The `--reload` flag enables auto-reload in development
- For production, use gunicorn with uvicorn workers

## 📞 Support

For issues or questions, check the logs or API documentation at `/docs`.
