# Abusive Word Detector

A real-time chat application with abusive word detection and filtering capabilities. This application allows users to create chat groups, tag other users, and report abusive content. It uses machine learning to detect potentially toxic messages and provides content filtering based on user permissions.

## Features

- User authentication and registration
- Real-time chat using WebSockets
- Create and manage chat groups
- Tag users in messages
- Automatic detection of abusive content using ML
- Manual reporting of abusive words
- Content filtering based on user permissions

## Technology Stack

- Django 5.1
- Channels for WebSockets
- Hugging Face Transformers for ML-based toxicity detection
- SQLite database
- HTML/CSS/JavaScript
- Tailwind CSS for styling
- HTMX for dynamic content loading

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip
- Git

### Installation

1. Clone the repository:

```bash
git clone https://github.com/username/Abusive-word-detector.git
cd abusive-word-detector
```
2. Create a virtual environment and activate it:
```bash
python -m venv venv
```
```bash
# For Windows
venv\Scripts\activate
# For Linux/Mac
source venv/bin/activate
```
3. Install the dependencies:
```bash
pip install poetry
poetry install
```
4. Apply migrations:
```bash
python manage.py makemigrations
``` 
```bash
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```
6. Run the development server:
```bash
python manage.py runserver
```
7. Access the application in your browser at http://localhost:8000

