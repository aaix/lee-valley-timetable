FROM python:3.14
WORKDIR /lvt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python3", "main.py", "--days", "14", "--file", "timetable.ics"]