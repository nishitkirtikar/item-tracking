# Start from an official Python base image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy dependencies file first and install them
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the rest of the app code
COPY app/ .

# Tell Docker which port the app listens on
EXPOSE 5000

# Command to run when the container starts
CMD ["python", "main.py"]