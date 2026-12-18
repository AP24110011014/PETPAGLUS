
# 🐾 PETPAGLUS — Pet Adoption Management System

PETPAGLUS is a web-based Pet Adoption Management System built using Python, Flask, and MySQL. It helps manage available pets, adoption records, partner shelters, staff information, and vaccination records through a simple web interface.

## ✨ Features

- **Available Pets:** Browse pets available for adoption.
- **Add Pets:** Register new pets with their names, types, and ages.
- **Pet Adoption:** Submit adopter details and complete the adoption process.
- **Adoption Records:** View adopted pets and their adoption details.
- **Shelter Management:** Display partner shelter information.
- **Staff Management:** View staff members and their associated shelters.
- **Vaccination Records:** Display vaccination information for pets.
- **Database Integration:** Store and retrieve application data using MySQL.
- **Secure Configuration:** Load database credentials and Flask secrets through environment variables.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Relational database |
| HTML5 | Page structure |
| CSS3 | Styling and animations |
| Jinja2 | Dynamic HTML templates |
| python-dotenv | Environment configuration |

## 📁 Project Structure

```text
PETPAGLUS/
│
├── app.py
├── database.sql
├── reset_db.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
│
└── templates/
    ├── base.html
    ├── index.html
    ├── add_pet.html
    ├── adopt.html
    ├── adopted.html
    ├── shelters.html
    ├── staff.html
    └── vaccinations.html
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PETPAGLUS
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own database credentials and a secure Flask secret key.

### 5. Set up the MySQL database

Open MySQL and execute the database setup script:

```sql
SOURCE path/to/database.sql;
```

### 6. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🔐 Security Notes

- Never upload your `.env` file.
- Keep database credentials private.
- Use a strong Flask secret key.
- Do not expose debug mode in production.

## 🚀 Future Enhancements

- User authentication and authorization.
- Pet image uploads.
- Advanced pet search and filtering.
- Adoption application tracking.
- Admin dashboard and analytics.
- Deployment to a cloud hosting platform.

## 👨‍💻 Project

**PETPAGLUS — Pet Adoption Management System**

Built with Python, Flask, MySQL, HTML, and CSS.
