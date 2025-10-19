# Mock Driver's License Generator

A production-ready web application for generating realistic mock US driver's licenses for testing and educational purposes.

## ⚠️ DISCLAIMER

**This tool is for educational and testing purposes ONLY.** Misuse of this tool for fraudulent purposes is illegal and punishable by law.

## Features

- 🎨 **Multi-State Support**: California, New York, Texas, and Florida
- 📝 **Custom Input**: Enter your own data or use randomly generated information
- 🖼️ **Photo Upload**: Optional photo upload with automatic resizing
- 🔒 **Security**: Session-based rate limiting (5 requests/hour)
- 📱 **Mobile-First**: Responsive design optimized for all devices
- 💾 **Export**: Download generated licenses as high-quality PNG (300 DPI)
- 🏷️ **Watermark**: Optional "MOCK ONLY" watermark for clarity

## Tech Stack

- **Backend**: Flask (Python)
- **Image Generation**: Pillow (PIL)
- **Data Generation**: Faker
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Deployment**: Vercel (Serverless)

## Local Development

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd DL-GENERATOR
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## Project Structure

```
DL-GENERATOR/
├── app.py                 # Flask application
├── main.py                # Core image generation logic
├── requirements.txt       # Python dependencies
├── vercel.json           # Vercel deployment configuration
├── templates/
│   └── index.html        # Main web interface
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   └── js/
│       └── app.js        # Frontend logic
└── README.md             # This file
```

## Usage

1. **Fill in the form** with driver's license information:
   - Full Name (required)
   - Date of Birth
   - Address
   - State (CA, NY, TX, FL)
   - License number (auto-generated if left blank)
   - Issue and expiration dates
   - Signature
   - Optional photo upload

2. **Click "Generate License"** to create the mock license

3. **Preview** the generated license in the right panel

4. **Download** the license as a PNG file

## API Endpoints

- `GET /` - Main application interface
- `POST /generate` - Generate driver's license (returns JSON with base64 image)
- `POST /download` - Download generated license as PNG file
- `GET /health` - Health check endpoint

## Deployment

### Vercel Deployment

This application is configured for deployment on Vercel:

1. Install Vercel CLI (if not already installed):
```bash
npm install -g vercel
```

2. Login to Vercel:
```bash
vercel login
```

3. Deploy:
```bash
vercel --prod
```

Or use the provided token:
```bash
vercel --token=YOUR_TOKEN --prod
```

### Environment Variables

No environment variables are required for basic functionality. For production, consider setting:

- `SECRET_KEY`: Flask secret key (auto-generated if not set)

## Security Features

- Input sanitization using bleach
- File upload validation (type and size)
- Session-based rate limiting
- No data storage (ephemeral generation)
- CORS headers for API security

## Browser Compatibility

- ✅ Chrome/Edge (latest)
- ✅ Firefox (latest)
- ✅ Safari (iOS/macOS)
- ✅ Mobile browsers (iOS/Android)

## License

This project is for educational purposes only. Use responsibly and legally.

## Contributing

Contributions are welcome! Please ensure any pull requests maintain the educational and legal nature of this project.

## Support

For issues or questions, please open an issue on the repository.

---

**Remember**: This tool generates MOCK licenses for testing purposes only. Any fraudulent use is illegal and unethical.
