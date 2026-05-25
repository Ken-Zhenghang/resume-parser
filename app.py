""" ## 3.  Implement a Web Application to Parse Resumes and Extract Structured Information(one month)

The overall framework can be divided into the following parts:

1. **Environment Setup**:
   - Configure environment variables and dependencies, such as loading configurations from a `.env` file, and installing and importing necessary Python libraries and modules.

2. **Data Model Definition**:
   - Use Pydantic to define structured data models for parsing and validating resume data. These models include `EducationExperience`, `WorkExperience`, `ProjectExperience`, `Other`, `Person`, and `Data` classes.

3. **LLM Configuration**:-
   - Set up prompt templates and language models (such as OpenAI's ChatGPT). Initialize and configure the model using `ChatPromptTemplate` and `ChatOpenAI`, specifying the parameters needed to process documents.

4. **Document Loading and Parsing**:
   - Use `PyPDFLoader`, `Docx2txtLoader`, and other document loaders to read and process uploaded files.
   - Define helper functions (such as `parse_date()` and `parse_resume()`) to parse and extract resume content.

5. **AWS S3 Storage Configuration and Operations**:
- **Configure Access Credentials**: Create an IAM user in the AWS Management Console and assign appropriate S3 access permissions. Generate and download the access key and secret key.
- **Install and Configure Boto3**, etc.

6. **Flask Application and API**:
   - Create a Flask application instance and configure Cross-Origin Resource Sharing (CORS).
   - Define API endpoints (such as `/parse_resume`) to handle HTTP POST requests for resume parsing, perform key validation, file retrieval, document loading, data parsing, and return structured data in JSON format.
   - Configure logging for debugging and monitoring, handling exceptions, and recording error logs. """

from dotenv import load_dotenv
import os
from pydantic import BaseModel, Field
from typing import List, Optional, ClassVar
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
import boto3
from botocore.exceptions import NoCredentialsError
from flask import Flask, request, jsonify,render_template
from flask_cors import CORS
from datetime import datetime
import logging


load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_KEY")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

class EducationExperience(BaseModel):
   instiution_name: Optional[str] = None
   degree:Optional[str] = None
   Major:Optional[str] = None
   start_date: str
   end_date:Optional[str]
   gpa:Optional[float] = None
   courses:Optional[str] = None
   location:Optional[str] = None
   
class WorkExperience(BaseModel):
   company_name:Optional[str] = None
   Job_title:Optional[str] = None
   start_date: str
   end_date:Optional[str]
   work_content:Optional[List[str]] = Field(default=None, description = "extract all work experience descriptions")
   
class ProjectExperience(BaseModel):
   Project_title:Optional[str] = None
   start_date: str
   end_date: str
   work_content:Optional[List[str]] = Field(default = None, description= "extract all project descriptions")
   role:str

class other(BaseModel):
   language:Optional[List[str]] = None
   certificate: Optional[List[str]] = None
   self_evaluation: Optional[List[str]] = None
   awards: Optional[List[str]] = None

class Person(BaseModel):
   name:Optional[str] = Field(default=None, description="The name of the person")
   email: Optional[str] = Field(default= None, description = "the email of the person")
   phone_number: Optional[str] = Field(default = None, description="the phone of the person")
   education_experience: Optional[List[EducationExperience]] = Field(default = None, description="the education experience of the person")
   work_experience: Optional[List[WorkExperience]] = Field(default = None, description = "the work experience of the person")
   project_experience:  Optional[List[ProjectExperience]] = Field(default = None, description = "the project experience of the person")
   skills: Optional[str] = Field(default = None, description = "the skills of the person")
   other: Optional[List[str]] = Field(default = None, description = "the extracted personal information includes languague proficienct, certifications, self_evaluation, and awards")

class Data(BaseModel):
   people: List[Person]

prompt = ChatPromptTemplate.from_messages(
   [
      (
         "system",
         "you are an expert extraction algorithm."
         "Only extract relevant information from the text"
         "if you do not know the value of an attribute asked to extract,"
         "return null for the attribute's value"
      ),
      # please see the how-to about imporving performance with
      # reference examples.
      # MessagesPlaceholder('examples),
      ("human", "{text}"),
   ]
)

model = ChatOpenAI(model = "gpt-3.5-turbo-0125", temperature = 0)

def parse_date(date_str):
   date_formats = [
      '%b %Y',
      '%b. %Y',
      '%Y',
      '%m-%Y',
      '%Y-%m-%d',
   ]

   for fmt in date_formats:
      try:
         return datetime.strptime(date_str, fmt).strftime('%Y-%m')
      except ValueError:
         continue
   return date_str

def parse_resume(resume_content:str) -> dict:
   documents = [resume_content]
   structured_llm = prompt | model.with_structured_output(Data)
   result = structured_llm.invoke(documents)
   
   for person in result.people:
      if person.education_experience:
         for edu_exp in person.education_experience:
             edu_exp.start_date = parse_date(edu_exp.start_date)
             edu_exp.end_date = parse_date(edu_exp.end_date)
             
      if person.work_experience:
         for work_exp in person.work_experience:
             work_exp.start_date = parse_date(work_exp.start_date)
             work_exp.end_date = parse_date(work_exp.end_date)

      if person.project_experience:
         for project_exp in person.project_experience:
            project_exp.start_date = parse_date(project_exp.start_date)
            project_exp.end_date = parse_date(project_exp.end_date)
            
   return result

valid_keys = set(os.getenv("API_KEYS", "").split(",")) if os.getenv("API_KEYS") else set()

s3 = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

log_file = 'app.log'
file_handler= logging.FileHandler(log_file)

formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)


app = Flask(__name__)
CORS(app)

from botocore.exceptions import NoCredentialsError, ClientError
def download_resume(file_path):
   try:
        temp_dir = 'temp/'
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)

        # 提取原始文件名
        original_file_name = os.path.basename(file_path)
        temp_file_path = os.path.join(temp_dir, original_file_name)

        logger.info(f"Attempting to download file from S3 to: {temp_file_path}")
        
        s3_key = "/".join(file_path.split("/")[3:])  # Extract the key from the file_path
        logger.info(f"Downloading file from S3 with key: {s3_key}")
        s3.download_file(S3_BUCKET_NAME, s3_key, temp_file_path)

        
        if os.path.exists(temp_file_path):
            logger.info(f"File downloaded successfully: {temp_file_path}")
        else:
            logger.error(f"File not found after download: {temp_file_path}")
            raise FileNotFoundError(f"File not found after download: {temp_file_path}")
                 
       
        return temp_file_path
   
   except Exception as e:
        logger.error(f"Failed to download file from S3: {e}")
        raise

# Function to load and parse the resume document
def load_and_parse_resume(file_path):
    if file_path.endswith('.pdf'):
        loader = PyPDFLoader(file_path)
    elif file_path.endswith('.docx') or file_path.endswith('.doc'):
        loader = Docx2txtLoader(file_path)
    else:
        logger.error("Unsupported file format")
        raise ValueError("Unsupported file format")

    documents = loader.load()
    logger.info("Resume documents loaded successfully")
    return parse_resume(documents)

@app.route('/parse_resume', methods=['POST'])
def parse_resume_endpoint():
    if 'key' not in request.headers or request.headers['key'] not in valid_keys:
        logger.error("Unauthorized request: No key provided or invalid key")
        return jsonify({"error": "Unauthorized"}), 401

    file_path = request.args.get('filePath')
    logger.info(f"Received request to parse resume from file path: {file_path}")
    if not file_path:
        logger.error("No file path provided in the request")
        return jsonify({"error": "No file path provided"}), 400 

    try:
        temp_file_path = download_resume(file_path)
        parsed_data = load_and_parse_resume(temp_file_path)
        logger.info("Resume parsed successfully")
        parsed_data_json = parsed_data.json()
        if parsed_data_json:
               return parsed_data_json
        else:
            logger.error("No resumes found in the specified path")
            return jsonify({"error": "No resumes found in the specified path"}), 404
    except ValueError as ve:
        logger.error(f"Error parsing resume: {ve}")
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        return jsonify({"error": f"Error parsing resume: {e}"}), 500
    finally:
        try:
            os.remove(temp_file_path)
            logger.info(f"Temporary file removed: {temp_file_path}")
        except OSError as e:
            logger.error(f"Error removing temporary file: {temp_file_path} - {e.strerror}")

if __name__ == '__main__':
    app.run(host='127.0.0.1', debug=False)
    
#1.WSGI server-Gunicorn 
#PPT report
# resume update-advising

# fine tune