FROM python:3.11-slim

WORKDIR /app

# Instala a Telethon (única dependência)
RUN pip install --no-cache-dir telethon

# O container buscará o export_zips.py no volume mapeado
CMD ["python", "export_zips.py"]