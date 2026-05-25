# Resume Parser

A production-ready web application for parsing resumes and extracting structured information using LangChain and LLMs.

## Project Overview

This application provides an API endpoint to parse resumes (PDF/DOCX format) and extract structured information including education, work experience, project experience, skills, and other relevant details. It integrates with AWS S3 for file storage and uses OpenAI's GPT models for intelligent parsing.

## Features

- **Multi-format Support**: Parse PDF and DOCX resume files
- **Structured Data Extraction**: Extract education, work experience, projects, skills, and personal information
- **AWS S3 Integration**: Secure file storage and retrieval
- **Production Ready**: Flask-based REST API with proper error handling and logging
- **API Key Authentication**: Secure endpoint access
- **Docker Support**: Easy deployment with Docker

## Architecture

```
┌─────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Client │────▶│ Flask API   │────▶│ Resume      │────▶│ OpenAI GPT │
│         │     │             │     │ Parser      │     │             │
└─────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                      │                     │                    │
                      ▼                     ▼                    ▼
               ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
               │ AWS S3      │     │ Pydantic    │     │ Structured  │
               │ Storage     │     │ Data Models │     │ Output      │
               └─────────────┘     └─────────────┘     └─────────────┘
```

## Tech Stack

- **Backend**: Python, Flask
- **LLM Framework**: LangChain
- **AI Models**: OpenAI GPT-3.5/4
- **Storage**: AWS S3
- **Data Validation**: Pydantic
- **Document Processing**: PyPDF2, python-docx
- **Deployment**: Gunicorn, Docker

## Installation

### Prerequisites

- Python 3.8+
- OpenAI API key
- AWS account with S3 access
- Docker (optional)

### Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd resume-parser
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. Run the application:
   ```bash
   python app.py
   # Or using Gunicorn for production:
   python run_gunicorn.py
   ```

## API Usage

### Parse Resume

**Endpoint**: `POST /parse_resume`

**Headers**:
- `key`: Your API key

**Query Parameters**:
- `filePath`: S3 file path to the resume

**Example Request**:
```bash
curl -X POST "http://localhost:5000/parse_resume?filePath=resumes/john_doe.pdf" \
  -H "key: your_api_key"
```

**Example Response**:
```json
{
  "people": [
    {
      "name": "John Doe",
      "email": "john.doe@example.com",
      "phone_number": "+1-234-567-8900",
      "education_experience": [
        {
          "institution_name": "Stanford University",
          "degree": "Master of Science",
          "major": "Computer Science",
          "start_date": "2018-09",
          "end_date": "2020-06",
          "gpa": 3.8,
          "courses": "Machine Learning, Data Structures, Algorithms"
        }
      ],
      "work_experience": [...],
      "project_experience": [...],
      "skills": "Python, Machine Learning, AWS, Docker",
      "other": ["English (Fluent)", "AWS Certified Solutions Architect"]
    }
  ]
}
```

## Data Models

The application uses Pydantic models for structured output:

- `Person`: Main container for individual resume data
- `EducationExperience`: Education history
- `WorkExperience`: Work history
- `ProjectExperience`: Project experience
- `Other`: Additional information (languages, certificates, awards)

## Deployment

### Docker Deployment

1. Build the Docker image:
   ```bash
   docker build -t resume-parser .
   ```

2. Run the container:
   ```bash
   docker run -p 5000:5000 --env-file .env resume-parser
   ```

### AWS Deployment

1. Deploy to AWS Elastic Beanstalk or ECS
2. Configure S3 bucket for resume storage
3. Set up API Gateway for external access

## Project Structure

```
resume-parser/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore file
├── run_gunicorn.py    # Gunicorn runner
├── templates/         # HTML templates
│   └── index.html     # Upload interface
└── README.md          # Project documentation
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- LangChain team for the amazing framework
- OpenAI for GPT models
- AWS for cloud infrastructure