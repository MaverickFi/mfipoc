# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy the pyproject.toml and poetry.lock files to install dependencies
COPY pyproject.toml poetry.lock /app/

# Prevent Poetry from creating a virtual environment inside Docker
RUN poetry config virtualenvs.create false

# Install the project dependencies
RUN poetry install --no-interaction --no-ansi

# Copy the entire project into the container
COPY . .


# # Command to run the application
# CMD ["python", "-m", "esho_abm.run"]

# Expose the port FastAPI will run on
EXPOSE 8000

# Command to run FastAPI server
CMD ["uvicorn", "run_api:app", "--host", "0.0.0.0", "--port", "8000"]
