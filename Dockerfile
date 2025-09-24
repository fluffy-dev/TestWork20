# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set the working directory in the container
WORKDIR /app

# Create a non-root user and group
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements/base.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r base.txt

# Copy the application code into the container
COPY ./src ./src
COPY logging.conf .

# The command to run the application will be provided by docker-compose

# Change the ownership of the app directory to our new user
RUN chown -R appuser:appgroup /app

# Switch to the non-root user
USER appuser
