FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Install Playwright browsers
RUN playwright install --with-deps chromium

# Copy application code
COPY . .

# Expose port (default 5000, but cloud providers use $PORT)
ENV PORT=5000
EXPOSE $PORT

# Command to run the app
# We need to run the scraper periodically? 
# For now, let's just run the web app. The user can trigger scraper manually or we can add a cron.
# Or we can run the scraper once on startup.
# Run scraper in background (&) so gunicorn starts immediately and binds port
CMD python -m scraper.main --headless & gunicorn --bind 0.0.0.0:$PORT web.app:app
