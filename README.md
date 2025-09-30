# 🔧 Tool Asset Management System

A comprehensive web-based tool for managing manufacturing tools and equipment with QR code integration, Excel import/export, and real-time tracking capabilities.

## ✨ Features

- **Tool Management**: Add, edit, and delete tool records
- **QR Code Integration**: Generate and scan QR codes for tools
- **Excel Import/Export**: Bulk import tools from Excel files
- **Real-time Search**: Search and filter tools instantly
- **Mobile Responsive**: Works on desktop and mobile devices
- **Database Support**: MySQL and PostgreSQL support
- **Free Deployment**: Ready for free cloud hosting

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd tool-asset-system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure database**
   - Update `database_config.py` with your database credentials
   - For local development, MySQL is recommended

4. **Run the application**
   ```bash
   python run.py
   ```

5. **Access the application**
   - Main interface: http://localhost:5000
   - QR Scanner: http://localhost:5000/scan

### Free Cloud Deployment

This application is ready for free deployment on multiple platforms:

#### 🚀 Railway (Recommended)
1. Push your code to GitHub
2. Connect Railway to your GitHub repository
3. Add a PostgreSQL database
4. Deploy automatically!

#### 🔄 Render
1. Connect your GitHub repository to Render
2. The `render.yaml` configuration will be auto-detected
3. Add a PostgreSQL database
4. Deploy!

#### 🐍 PythonAnywhere
1. Upload your files to PythonAnywhere
2. Install dependencies in the Bash console
3. Configure the web app
4. Use the included MySQL database

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## 📁 Project Structure

```
tool-asset-system/
├── app.py                 # Main Flask application
├── run.py                 # Application startup script
├── database_config.py     # Database configuration
├── requirements.txt       # Python dependencies
├── Procfile              # Heroku deployment
├── render.yaml           # Render deployment config
├── railway.json          # Railway deployment config
├── templates/            # HTML templates
│   ├── index.html        # Main interface
│   └── scan.html         # QR scanner page
├── static/              # Static assets
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   ├── js/
│   │   ├── app.js        # Main JavaScript
│   │   └── qr-scanner.js # QR scanner functionality
│   └── images/           # Images and icons
└── uploads/              # Temporary file storage
```

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: MySQL (local) / PostgreSQL (cloud)
- **Frontend**: HTML5, CSS3, JavaScript
- **QR Codes**: jsQR library
- **Excel Processing**: pandas, openpyxl
- **Deployment**: Railway, Render, PythonAnywhere

## 📊 Database Schema

The application uses a comprehensive tool schema with fields for:
- Basic tool information (number, plant, line, stage)
- Technical specifications (make, type, model, position)
- Operational data (status, application, range, torque)
- Maintenance tracking (calibration, dates, responsible person)
- Financial data (cost, supplier, warranty)
- Custom fields and notes

## 🔧 Configuration

### Environment Variables

- `DATABASE_URL`: Database connection string (auto-set by hosting platforms)
- `SECRET_KEY`: Flask secret key for sessions
- `FLASK_ENV`: Set to 'production' for cloud deployment

### Database Configuration

The application automatically detects the database type:
- **Local Development**: Uses MySQL configuration
- **Cloud Deployment**: Uses PostgreSQL from `DATABASE_URL`

## 📱 Mobile Support

The application is fully responsive and includes:
- Mobile-optimized QR scanner
- Touch-friendly interface
- Responsive design for all screen sizes

## 🔒 Security Features

- Input validation and sanitization
- SQL injection prevention
- File upload restrictions
- Secure session management

## 📈 Performance

- Optimized database queries
- Efficient file processing
- Minimal external dependencies
- Fast loading times

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For support and questions:
1. Check the [Deployment Guide](DEPLOYMENT_GUIDE.md)
2. Review the application logs
3. Test locally first
4. Verify all configuration files

## 🎯 Roadmap

- [ ] User authentication and roles
- [ ] Advanced reporting features
- [ ] API documentation
- [ ] Mobile app development
- [ ] Integration with external systems

---

**Ready to deploy your Tool Asset Management System for FREE!** 🚀

Choose your preferred hosting platform and follow the deployment guide to get your application live on the web.