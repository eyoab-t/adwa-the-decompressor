FROM python:3.12-slim
WORKDIR /app

# The service only uses the Python standard library.
COPY serve.py .
COPY bin-sdk/lz-hard ./

# The flag is injected at runtime by the Adwa CTF platform as /flag,
# /app/flag.txt or FLAG/ADWA_FLAG/CHALLENGE_FLAG.  Do not bake it into the image.
EXPOSE 8098
CMD ["python", "serve.py"]
