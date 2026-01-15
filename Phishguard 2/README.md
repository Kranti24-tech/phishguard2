# 🔍 URL Existence Scanner

A simple yet powerful Flask web application that checks if URLs exist and are reachable. Perfect for validating links, checking website availability, and troubleshooting connectivity issues.

## ✨ Features

- **DNS Resolution Check**: Verifies if the domain name can be resolved
- **HTTP Reachability Test**: Checks if the URL responds to HTTP requests
- **Automatic Protocol Addition**: Automatically adds `https://` if missing
- **Redirect Tracking**: Shows final URL after following redirects
- **Detailed Status Information**: Displays HTTP status codes, IP addresses, and error messages
- **Beautiful UI**: Clean, modern interface with color-coded results
- **Real-time Scanning**: Instant feedback with loading indicators

## 🎯 What It Checks

1. ✅ **DNS Resolution**: Does the domain exist?
2. ✅ **HTTP Status**: Is the server responding?
3. ✅ **Redirects**: Where does the URL ultimately lead?
4. ✅ **IP Address**: What's the resolved IP?
5. ✅ **Error Handling**: Clear error messages for troubleshooting

## 📋 Requirements

- Python 3.7 or higher
- Flask
- requests library

## 🚀 Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Usage

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://127.0.0.1:5000
   ```

3. **Enter a URL** in the input field:
   - Examples: `google.com`, `github.com/about`, `https://example.com`

4. **Click "Scan"** to check the URL

5. **View Results**:
   - ✅ **Green**: URL is reachable
   - ⚠️ **Orange**: URL not reachable but domain exists
   - ❌ **Red**: Domain doesn't exist or DNS failed

## 📊 Result Details

The scanner provides comprehensive information:

- **Original URL**: What you entered
- **Checked URL**: Normalized URL with protocol
- **Domain**: Extracted domain name
- **DNS Resolved**: Whether domain lookup succeeded (Yes/No + IP)
- **HTTP Status**: Response code (200, 404, 500, etc.)
- **Final URL**: Final destination after redirects
- **Redirects**: Number of redirects followed
- **Error Messages**: Detailed error information if failed

## 🔧 How It Works

1. **URL Normalization**: Adds `https://` if protocol is missing
2. **DNS Check**: Uses `socket.gethostbyname()` to resolve domain
3. **HTTP Check**: Uses `requests` library to:
   - First try HEAD request (faster)
   - Fallback to GET if HEAD fails
   - Follow redirects automatically
   - Capture status codes and errors

## 🛡️ Error Handling

The app handles various scenarios:

- ❌ DNS lookup failures
- ❌ Connection timeouts
- ❌ SSL certificate errors
- ❌ Invalid URL formats
- ❌ Too many redirects
- ❌ HTTP errors (404, 500, etc.)

## 📁 Project Structure

```
url-existence-scanner/
│
├── app.py              # Flask backend with URL checking logic
├── templates/
│   └── index.html      # Frontend with HTML, CSS, and JavaScript
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🎨 UI Features

- Gradient purple background
- Centered, card-based layout
- Responsive design
- Smooth animations
- Color-coded results (green/orange/red)
- Loading spinner during scans
- Enter key support for quick scanning

## 🔍 Use Cases

- **Link Validation**: Check if URLs in your content are still valid
- **Website Monitoring**: Verify if websites are up
- **Troubleshooting**: Debug connectivity issues
- **Redirect Analysis**: See where URLs ultimately lead
- **DNS Testing**: Check domain resolution

## 🚨 Limitations

- 10-second timeout for HTTP requests
- Follows up to 30 redirects (requests default)
- Requires internet connection
- Some websites may block automated requests

## 🤝 Contributing

Feel free to fork, modify, and improve this application!

## 📝 License

Free to use for any purpose.

---

**Developed by AI Developer** 🤖
