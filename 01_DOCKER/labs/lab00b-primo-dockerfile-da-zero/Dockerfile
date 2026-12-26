FROM python:3.12-slim

# Esiste solamente durante la fase di build dell'immagine
ARG CHI_COMPILA="Francesco Matano"

# Esiste anche durante la fase di run del container
ENV AUTORE_IMMAGINE=${CHI_COMPILA} \ 
    APP_TITOLO="Il Mio Primo Container Custom" \
    PYTHONUNUFFERED=1

# Indica la cartella di lavoro che sta venendo utilizzata in questo momento
# funziona esattmente come un cd ti sposta in quella directory e te esegue i
# vari comandi partendo da quella dir
WORKDIR /app

RUN useradd -u 10001 -M -s /sbin/nologin appuser && \
    date > /app/build_timestamp.txt

COPY saluto.py .

USER 10001 

ENTRYPOINT ["python3", "/app/saluto.py"]
CMD ["--modalita=default", "--livello=base"]



